"""India-first synthetic catalogue; Indian manufacturing origin is not verified. No live supplier or demand claims."""
PRODUCTS = []
_ITEMS = [
    ('desk-lamp', 'Arc desk lamp', 'Workspace', 'lamp', '450.00', '1499.00', 'Adjustable arm · warm LED · Indian plug', 'black / Indian plug'),
    ('travel-bottle', 'Everyday travel bottle', 'Lifestyle', 'bottle', '280.00', '999.00', '600 ml · stainless steel · screw lid', 'sage / 600 ml'),
    ('desk-organizer', 'Modular desk tray', 'Workspace', 'tray', '220.00', '899.00', 'Three compartments · recycled plastic', 'sand / medium'),
    ('canvas-tote', 'Handblock-style cotton tote', 'Lifestyle', 'bag', '180.00', '799.00', 'Cotton canvas · block-print pattern · inner pocket', 'natural / large'),
    ('plant-pot', 'Terracotta-style planter', 'Home', 'pot', '300.00', '1199.00', 'Ceramic · drainage hole · saucer', 'terracotta / 15 cm'),
    ('laptop-stand', 'Fold laptop stand', 'Workspace', 'stand', '550.00', '1799.00', 'Aluminium · folding · silicone pads', 'silver / 13–16 inch'),
    ('storage-basket', 'Woven storage basket', 'Home', 'basket', '350.00', '1299.00', 'Cotton rope · carry handles', 'cream / 25 cm'),
    ('notebook', 'Kraft study notebook', 'Stationery', 'book', '120.00', '599.00', 'A5 · 160 dotted pages · cloth cover', 'olive / A5'),
    ('cable-kit', 'Cable tidy kit', 'Workspace', 'cable', '90.00', '499.00', 'Six reusable clips · adhesive base', 'black / six pack'),
    ('travel-pouch', 'Weekender pouch', 'Lifestyle', 'pouch', '200.00', '899.00', 'Zipped compartments · woven fabric', 'orange / medium'),
    ('bookends', 'Arch bookends', 'Home', 'arch', '400.00', '1399.00', 'Pair · powder-coated steel', 'forest / pair'),
    ('coasters', 'Cork coaster set', 'Home', 'coaster', '100.00', '599.00', 'Four round coasters · natural cork', 'natural / four pack'),
]
for pid, name, category, shape, cost, price, facts, variant in _ITEMS:
    PRODUCTS.append(dict(id=pid, name=name, category=category, shape=shape, cost=cost,
                         price=price, facts=facts, variant=variant, currency='INR', market='India', origin_status='Manufacturing origin unverified',
                         evidence=[dict(id=f'{pid}-spec-v1', title='Demo product specification',
                                        text=f'{name}: {facts}. Variant: {variant}.',
                                        observed_at='2026-10-10', synthetic=True)]))

def product(pid):
    return next((p for p in PRODUCTS if p['id'] == pid), None)
