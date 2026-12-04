"""Dependency-free static context generation and validation. Never imports the app."""
import ast
import hashlib
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
PLAN_SECTIONS = (
    'Objective', 'Background', 'Current Behaviour', 'Desired Behaviour', 'Scope',
    'Out of Scope', 'Relevant Context', 'Constraints', 'Assumptions', 'Open Questions',
    'Proposed Approach', 'Milestones', 'Progress Log', 'Decisions', 'Files Changed',
    'Validation', 'Discoveries', 'Risks', 'Remaining Work', 'Completion Criteria', 'Final Outcome',
)
STATUSES = {'draft', 'current', 'proposed', 'generated', 'deprecated', 'superseded', 'historical', 'active', 'completed'}
REQUIRED = ('AGENTS.md', 'CLAUDE.md', '.github/copilot-instructions.md', 'docs/index.md',
            'docs/plans/active/README.md', 'docs/plans/backlog.md', 'docs/plans/technical-debt.md',
            'docs/engineering/commands.md', 'docs/architecture/overview.md', 'docs/product/requirements.md')


def read(root, path):
    return (root / path).read_text(encoding='utf-8')


def source_link(path):
    return f'[{path}](../../{path})'


def generated_header(title, sources, root):
    digest = hashlib.sha256()
    for path in sorted(sources):
        digest.update(path.encode() + b'\0' + (root / path).read_bytes() + b'\0')
    return ('---\nstatus: generated\nowner: unknown\n---\n\n'
            f'# {title}\n\nGenerated; do not edit manually. Refresh from repository root with '
            '`python3 scripts/context/refresh-generated-context`.\n\n'
            f'Source fingerprint: `{digest.hexdigest()}`. No application imports, local dotenv values, '
            'runtime databases or network calls are used.\n\n')


def generate(root=ROOT):
    python_files = sorted(p.relative_to(root).as_posix() for p in (root / 'backend/app').glob('*.py'))
    browser_files = sorted(p.relative_to(root).as_posix() for p in (root / 'frontend/src').glob('*.js'))
    trees = {p: ast.parse(read(root, p), filename=p) for p in python_files}
    outputs = {}
    route_sources = ['backend/app/main.py', 'backend/app/voice.py']
    routes = []
    for path in route_sources:
        tree = trees[path]
        prefixes = {'app': ''}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                if isinstance(node.value.func, ast.Name) and node.value.func.id == 'APIRouter':
                    prefix = next((ast.literal_eval(k.value) for k in node.value.keywords if k.arg == 'prefix'), '')
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            prefixes[target.id] = prefix
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for dec in node.decorator_list:
                if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                        and isinstance(dec.func.value, ast.Name) and dec.func.value.id in prefixes
                        and dec.func.attr in {'get', 'post', 'put', 'patch', 'delete'} and dec.args):
                    continue
                route = prefixes[dec.func.value.id] + ast.literal_eval(dec.args[0])
                code = next((ast.unparse(k.value) for k in dec.keywords if k.arg == 'status_code'), '200')
                args = ', '.join(f'{a.arg}: {ast.unparse(a.annotation)}' for a in node.args.args if a.annotation) or 'none'
                routes.append((route, dec.func.attr.upper(), code, args, path, node.name))
    body = generated_header('API route inventory', route_sources, root)
    body += ('Static inventory of declared handlers, not the complete OpenAPI schema. FastAPI also supplies '
             '`/docs`, `/redoc` and `/openapi.json`. Request defaults, validation/errors and lifecycle semantics '
             'remain in source and runtime OpenAPI. Parameter names expose schema references, not credentials.\n\n'
             '| Method | Path | Success status | Typed parameters | Handler |\n|---|---|---|---|---|\n')
    for route, method, code, args, path, name in sorted(routes):
        body += f'| {method} | `{route}` | {code} | `{args}` | {source_link(path)} `{name}` |\n'
    outputs['docs/generated/api-reference.md'] = body

    path = 'backend/app/store.py'
    sql = []
    for node in ast.walk(trees[path]):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == 'executescript' and node.args
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            sql.append(node.args[0].value)
    if not sql:
        raise ValueError('No static schema found; update generator for new storage architecture')
    tables = re.findall(r'CREATE TABLE IF NOT EXISTS\s+(\w+)\((.*?)\);', '\n'.join(sql), re.S)
    body = generated_header('SQLite schema inventory', [path], root)
    body += f'Source: {source_link(path)}. Document body fields are application JSON, not SQL columns. No migration ledger is declared here.\n\n'
    for name, columns in tables:
        body += f'## {name}\n\n```sql\nCREATE TABLE {name}({columns.strip()});\n```\n\n'
    outputs['docs/generated/database-schema.md'] = body

    env_sources = python_files + browser_files + ['frontend/playwright.config.js', 'backend/.env.example']
    env = {}
    for path in python_files:
        for node in ast.walk(trees[path]):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and ((isinstance(node.func.value, ast.Name) and node.func.value.id == 'os' and node.func.attr == 'getenv')
                         or (ast.unparse(node.func.value) == 'os.environ' and node.func.attr == 'get'))
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                env.setdefault(node.args[0].value, set()).add(path)
            if (isinstance(node, ast.Subscript) and ast.unparse(node.value) == 'os.environ'
                    and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str)):
                env.setdefault(node.slice.value, set()).add(path)
    for path in browser_files + ['frontend/playwright.config.js']:
        for name in re.findall(r'process\.env\.([A-Z][A-Z0-9_]*)', read(root, path)):
            env.setdefault(name, set()).add(path)
    # Names only: never copy any dotenv values, even from the public example.
    for name in re.findall(r'^([A-Z][A-Z0-9_]*)\s*=', read(root, 'backend/.env.example'), re.M):
        env.setdefault(name, set()).add('backend/.env.example')
    body = generated_header('Environment variable inventory', env_sources, root)
    body += ('Static names and usage sites only. Defaults and operational meaning are in '
             '[local development](../runbooks/local-development.md) and [integrations](../architecture/integrations.md). '
             'CRA/shell tooling also recognizes PORT, BROWSER and CI; these are not application reads listed below. '
             'Dynamic variable names and alternative JS env syntax require generator updates.\n\n'
             '| Variable | Source sites |\n|---|---|\n')
    for name, sources in sorted(env.items()):
        body += f'| `{name}` | {", ".join(source_link(p) for p in sorted(sources))} |\n'
    outputs['docs/generated/environment-reference.md'] = body

    dep_sources = python_files + browser_files + ['backend/requirements.txt', 'frontend/package.json']
    body = generated_header('Dependency inventory', dep_sources, root)
    body += ('Declared direct dependencies and static imports; not a transitive lockfile/security audit. '
             'Frontend side-effect CSS imports are included. Dynamic imports are not resolved.\n\n'
             '## Backend direct requirements\n\n```text\n' + read(root, 'backend/requirements.txt').strip() + '\n```\n\n')
    import json
    manifest = json.loads(read(root, 'frontend/package.json'))
    body += '## Frontend direct requirements\n\n| Group | Package | Declared version |\n|---|---|---|\n'
    for group in ('dependencies', 'devDependencies'):
        for name, version in sorted(manifest.get(group, {}).items()):
            body += f'| {group} | {name} | `{version}` |\n'
    body += '\n## Source imports\n\n| Module | Imports |\n|---|---|\n'
    for path in python_files:
        imports = set()
        for node in ast.walk(trees[path]):
            if isinstance(node, ast.Import):
                imports.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                base = '.' * node.level + (node.module or '')
                imports.add(base + (' (' + ', '.join(a.name for a in node.names) + ')'))
        if imports:
            body += f'| {source_link(path)} | {", ".join(f"`{i}`" for i in sorted(imports))} |\n'
    for path in browser_files:
        imports = re.findall(r'''(?:from\s*|import\s*)['"]([^'"]+)['"]''', read(root, path))
        body += f'| {source_link(path)} | {", ".join(f"`{i}`" for i in sorted(set(imports))) or "none"} |\n'
    outputs['docs/generated/dependency-graph.md'] = body
    return outputs


def drift(root=ROOT):
    return [f'{path}: generated context missing or stale; run refresh-generated-context'
            for path, content in generate(root).items()
            if not (root / path).exists() or read(root, path) != content]


def without_code(text):
    return re.sub(r'^(```|~~~).*?^\1[^\n]*$', '', text, flags=re.M | re.S)


def metadata(text, path):
    """Validate the intentionally small frontmatter subset used by this repository."""
    errors, data = [], {}
    if not text.startswith('---\n'):
        return data, errors
    end = text.find('\n---\n', 4)
    if end < 0:
        return data, [f'{path}: unclosed frontmatter']
    current = None
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if re.fullmatch(r'  - .+', line) and current and isinstance(data[current], list):
            data[current].append(line[4:])
            continue
        match = re.fullmatch(r'([a-z_]+):(?: (.*))?', line)
        if not match:
            errors.append(f'{path}: invalid supported frontmatter syntax: {line}')
            continue
        key, value = match.groups()
        if key in data:
            errors.append(f'{path}: duplicate metadata key {key}')
        data[key] = value if value else []
        current = key
    if not isinstance(data.get('status'), str) or data['status'] not in STATUSES:
        errors.append(f'{path}: invalid or missing status')
    if not data.get('owner'):
        errors.append(f'{path}: missing owner (use unknown if unassigned)')
    for key in ('last_verified', 'created', 'last_updated'):
        if key in data:
            try:
                date.fromisoformat(data[key])
            except (ValueError, TypeError):
                errors.append(f'{path}: invalid {key} date')
    if isinstance(data.get('status'), str) and data['status'] in {'current', 'historical', 'proposed'} and 'last_verified' not in data:
        errors.append(f'{path}: missing last_verified')
    for key in ('applies_to', 'related_documents', 'related_areas'):
        if key in data and not isinstance(data[key], list):
            errors.append(f'{path}: {key} must be a path list')
    return data, errors


def anchors(text):
    counts, result = {}, set()
    for title in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', without_code(text), re.M):
        title = re.sub(r'[^\w\- ]', '', title.lower()).replace(' ', '-')
        count = counts.get(title, 0)
        result.add(title if not count else f'{title}-{count}')
        counts[title] = count + 1
    return result


def check_document(root, path):
    text = path.read_text(encoding='utf-8')
    name = path.relative_to(root).as_posix()
    meta, errors = metadata(text, name)
    clean = without_code(text)
    references = dict(re.findall(r'^\[([^\]]+)\]:\s*(\S+)', clean, re.M))
    targets = re.findall(r'\[[^\]\n]*\]\((<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\)', clean)
    targets.extend(references.values())
    for label, ref in re.findall(r'\[([^\]\n]+)\]\[([^\]\n]*)\]', clean):
        if (ref or label) not in references:
            errors.append(f'{name}: undefined link reference {ref or label}')
    for raw in targets:
        target = raw.strip('<>')
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            continue
        dest = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
        if not dest.is_relative_to(root.resolve()):
            errors.append(f'{name}: link escapes repository: {target}')
        elif not dest.exists():
            errors.append(f'{name}: missing link target: {target}')
        elif parsed.fragment and dest.suffix == '.md' and unquote(parsed.fragment) not in anchors(dest.read_text(encoding='utf-8')):
            errors.append(f'{name}: missing heading anchor: {target}')
    for key in ('applies_to', 'related_documents', 'related_areas'):
        for ref in meta.get(key, []) if isinstance(meta.get(key), list) else []:
            if not (root / ref).exists():
                errors.append(f'{name}: missing metadata path {ref}')
    # Check path-shaped inline references, not examples inside fenced code.
    for ref in re.findall(r'`((?:backend|frontend|docs|scripts)/[^`\s*{}<>]+)`', clean):
        if not (root / ref.rstrip('/')).exists():
            errors.append(f'{name}: missing inline path {ref}')
    if name.startswith(('docs/plans/active/', 'docs/plans/completed/')) and path.name != 'README.md':
        expected = 'active' if '/active/' in name else 'completed'
        if meta.get('status') != expected:
            errors.append(f'{name}: plan status must be {expected}')
        for key in ('created', 'last_updated', 'related_areas'):
            if not meta.get(key):
                errors.append(f'{name}: missing plan metadata {key}')
        headings = re.findall(r'^## (.+)$', clean, re.M)
        for section in PLAN_SECTIONS:
            if section not in headings:
                errors.append(f'{name}: missing plan section {section}')
        if expected == 'completed' and '- [ ]' in clean:
            errors.append(f'{name}: completed plan still has unchecked milestones')
    if isinstance(meta.get('status'), str) and meta['status'] in {'deprecated', 'superseded'} and not meta.get('related_documents'):
        errors.append(f'{name}: deprecated/superseded document needs related_documents replacement')
    return errors


def boundary_errors(root):
    errors = []
    for path in (root / 'backend/app').glob('*.py'):
        for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ''] if isinstance(node, ast.ImportFrom) else []
            if any(n == 'tests' or n.startswith(('tests.', 'backend.tests')) for n in names):
                errors.append(f'{path.relative_to(root)}: production backend imports tests')
    for path in (root / 'frontend/src').rglob('*.js'):
        text = path.read_text()
        if re.search(r'\b(?:GROQ_API_KEY|GOOGLE_API_KEY)\b', text):
            errors.append(f'{path.relative_to(root)}: provider credential name in frontend source')
        for imported in re.findall(r'''(?:from\s*|import\s*)['"]([^'"]+)['"]''', text):
            if imported.startswith('.') and not (path.parent / imported).resolve().is_relative_to((root / 'frontend/src').resolve()):
                errors.append(f'{path.relative_to(root)}: import escapes frontend/src: {imported}')
    return errors


def validate(root=ROOT):
    errors = [f'Missing required context: {p}' for p in REQUIRED if not (root / p).is_file()]
    paths = list((root / 'docs').rglob('*.md'))
    paths += list(root.glob('*.md')) + list((root / 'scripts/context').glob('*.md'))
    paths += [root / p for p in ('backend/AGENTS.md', 'frontend/AGENTS.md', 'frontend/README.md', '.github/copilot-instructions.md')]
    for path in sorted(set(paths)):
        if path.is_file():
            errors.extend(check_document(root, path))
    adr_ids = {}
    for path in (root / 'docs/architecture/decisions').glob('ADR-*.md'):
        identifier = re.match(r'ADR-(\d+)', path.name)
        if not identifier:
            errors.append(f'{path}: invalid ADR identifier')
        elif identifier[1] in adr_ids:
            errors.append(f'Duplicate ADR identifier {identifier[1]}: {adr_ids[identifier[1]]}, {path}')
        else:
            adr_ids[identifier[1]] = path
    for relative in ('CLAUDE.md', '.github/copilot-instructions.md'):
        path = root / relative
        if path.exists() and ('AGENTS.md' not in path.read_text() or len(path.read_text().splitlines()) > 30):
            errors.append(f'{relative}: adapter must point to AGENTS.md and stay <=30 lines')
    if (root / 'AGENTS.md').exists() and len(read(root, 'AGENTS.md').splitlines()) > 100:
        errors.append('AGENTS.md exceeds 100 lines; move detail to routed docs')
    errors.extend(boundary_errors(root))
    return errors


def report(errors):
    for error in errors:
        print('ERROR:', error)
    if not errors:
        print('Context checks passed.')
    return 1 if errors else 0
