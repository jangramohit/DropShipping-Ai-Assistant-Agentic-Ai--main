const { test, expect } = require("@playwright/test");

test('India research brief, saved sample report and evidence labels', async ({ page }) => {
  await page.goto('/#discover');
  await expect(page.getByRole('heading', {name:/Research your next product/})).toBeVisible();
  await page.getByLabel('Your product or niche').fill('Affordable artisan gifts');
  await page.getByLabel('Market focus').selectOption('Tier 2 & 3 cities');
  await page.getByLabel('Research language').selectOption('Hinglish');
  await page.getByRole('button', {name:'Start research →'}).click();
  await expect(page.getByRole('heading',{name:'Where the opportunity might be.'})).toBeVisible({timeout:30000});
  await expect(page.getByText(/These sample ideas are not tailored to your brief/)).toBeVisible();
  await expect(page.getByText('Manufacturing origin not verified').first()).toBeVisible();
  await expect(page.getByText('Unvalidated hypothesis', {exact:true}).first()).toBeVisible();
  await expect(page.locator('.idea-card')).toHaveCount(3);
  await page.reload();
  await expect(page.getByRole('heading',{name:'Affordable artisan gifts'})).toBeVisible();
  await page.screenshot({path:'test-results/india-research-report.png',fullPage:true});
  const selected = await page.locator('.idea-card h2').first().textContent();
  await page.getByRole('link',{name:'Select product → Selling studio'}).first().click();
  await expect(page.getByLabel('Product name')).toHaveValue(selected);
  await expect(page.getByLabel('Language',{exact:true})).toHaveValue('Hinglish');
  await expect(page.getByLabel('Confirmed product facts')).toHaveValue('');
  await page.reload();
  await expect(page.getByLabel('Product name')).toHaveValue(selected);
});

test('professional interface does not expose provider setup in errors', async ({ page }) => {
  await page.route('**/api/v1/research', async route => {
    if (route.request().method() === 'POST') {
      await route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({detail:'Add GROQ_API_KEY to backend/.env and restart the backend to enable Groq research.'})});
    } else await route.continue();
  });
  await page.goto('/#discover');
  await expect(page.getByRole('heading',{name:'Research your next product.'})).toBeVisible();
  await expect(page.locator('body')).not.toContainText(/Groq|API key|college project|demo student/i);
  await page.getByLabel('Your product or niche').fill('Home essentials');
  await page.getByRole('button',{name:'Start research →'}).click();
  await expect(page.getByRole('alert')).toHaveText('Research is temporarily unavailable. Please try again later.');
  await expect(page.locator('body')).not.toContainText(/GROQ_API_KEY|backend\/\.env/i);
});

test('selling studio generates saved platform drafts and growth plan', async ({page}) => {
  await page.goto('/#sell');
  await expect(page.getByRole('link',{name:'Catalogue',exact:true})).toHaveCount(0);
  await page.getByLabel('Product name').fill('Cotton tote');
  await page.getByLabel('Audience',{exact:true}).fill('Indian commuters');
  await page.getByLabel('Confirmed product facts').fill('Cotton fabric with two handles and an internal pocket.');
  await page.getByLabel('Selling price').fill('799');
  await page.getByLabel('Variable cost per order').fill('400');
  await page.getByRole('button',{name:'Create campaign',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Ad drafts',exact:true})).toBeVisible({timeout:20000});
  await expect(page.locator('.ad-draft')).toHaveCount(2);
  await expect(page.locator('.economics-grid')).toContainText('₹399');
  await expect(page.locator('.growth-grid article')).toHaveCount(3);
  await page.screenshot({path:'test-results/selling-desktop.png',fullPage:true});
  await page.reload();
  await expect(page.getByRole('heading',{name:'Ad drafts',exact:true})).toBeVisible();
  await page.getByRole('link',{name:'New campaign'}).click();
  await expect(page.locator('.saved-campaign').first()).toContainText('Cotton tote');
  await page.setViewportSize({width:390,height:844});
  await expect(page.getByRole('button',{name:'Create campaign',exact:true})).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy();
  await page.screenshot({path:'test-results/selling-mobile.png',fullPage:true});
});

test('launch checklist saves blockers, notes and completed tasks', async ({page}) => {
  await page.goto('/#home');
  await expect(page.getByRole('heading',{name:'Build something worth buying.'})).toBeVisible();
  await page.getByRole('link',{name:'Launch planner',exact:true}).click();
  await page.getByRole('button',{name:'New launch',exact:true}).click();
  await page.getByLabel('Product name').fill('Launch test tote');
  await page.getByLabel('Launch date').fill('2027-12-01');
  const creation=page.waitForResponse(response=>response.url().endsWith('/launches')&&response.request().method()==='POST'&&response.status()===201);
  await page.getByRole('button',{name:'Create launch plan'}).click();
  const createdPlan=await (await creation).json();
  await expect(page.getByLabel('Choose launch plan')).toHaveValue(createdPlan.id);
  const task=page.locator('.launch-task').first();
  await task.getByRole('combobox').selectOption('blocked');
  await task.getByText('Notes & blockers',{exact:true}).click();
  await task.getByRole('textbox').fill('  Waiting for supplier sample  ');
  await task.getByRole('button',{name:'Save changes'}).click();
  await expect(page.locator('.launch-blockers strong')).toHaveText('1');
  await expect(task.getByRole('textbox')).toHaveValue('Waiting for supplier sample');
  await expect(task.getByRole('button',{name:'Saved',exact:true})).toBeDisabled();
  await page.reload();
  await expect(page.locator('.launch-blockers strong')).toHaveText('1');
  await page.getByRole('button',{name:'Blocked',exact:true}).click();
  await expect(page.locator('.launch-task')).toHaveCount(1);
  await page.locator('.launch-task summary').click();
  await expect(page.locator('.launch-task').getByRole('textbox')).toHaveValue('Waiting for supplier sample');
  await page.locator('.launch-task').getByRole('combobox').selectOption('done');
  await page.locator('.launch-task').getByRole('button',{name:'Save changes'}).click();
  await expect(page.getByText('No tasks in this view.')).toBeVisible();
  await page.getByRole('button',{name:'All tasks'}).click();
  await page.screenshot({path:'test-results/launch-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
  await page.screenshot({path:'test-results/launch-mobile.png',fullPage:true});
});

test('customer voice CSV evidence and launch handoff', async ({page}) => {
  await page.goto('/#launch');
  await page.getByRole('button',{name:'New launch',exact:true}).click();
  await page.getByLabel('Product name').fill('Voice organiser');
  await page.getByLabel('Launch date').fill('2027-12-01');
  await page.getByRole('button',{name:'Create launch plan'}).click();
  await expect(page.locator('.launch-summary')).toContainText('Voice organiser');
  await page.goto('/#voice?product=Kitchen%20organiser');
  await expect(page.getByLabel('Product name')).toHaveValue('Kitchen organiser');
  await page.locator('input[type=file]').setInputFiles({name:'reviews.csv',mimeType:'text/csv',buffer:Buffer.from('review,rating\n"Adhesive came loose",2\n"Dimensions are unclear",3\n"Easy to assemble",5')});
  await expect(page.getByLabel('Input format',{exact:true})).toHaveValue('csv');
  await page.getByRole('button',{name:'Analyse reviews'}).click();
  await expect(page.locator('.voice-finding')).toHaveCount(1,{timeout:20000});
  await page.getByText('Read supporting reviews (1)').click();
  await expect(page.locator('blockquote')).toContainText('Adhesive came loose');
  await page.getByRole('button',{name:'Add to launch plan'}).click();
  await expect(page.getByRole('status')).toContainText('Supplier check added');
  await page.screenshot({path:'test-results/voice-desktop.png',fullPage:true});
  await page.reload();
  await page.locator('.voice-saved').first().click();
  await expect(page.locator('.voice-finding')).toHaveCount(1);
  await page.setViewportSize({width:390,height:844});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
  await page.screenshot({path:'test-results/voice-mobile.png',fullPage:true});
  await page.goto('/#launch');
  await expect(page.locator('.launch-task').last()).toContainText('Ask the supplier to review');
});
