const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const fs = require('node:fs/promises');
const {chromium} = require('playwright');

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
  try {
    const ctx=await browser.newContext({offline:true,acceptDownloads:true});
    const page=await ctx.newPage();
    const errors=[], external=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.on('request',req=>{if(/^https?:/.test(req.url())) external.push(req.url());});
    const file=pathToFileURL(path.resolve(__dirname,'../index.html')).href;
    await page.goto(file);
    const catalog=JSON.parse(await fs.readFile(path.resolve(__dirname,'../data/resources.json'),'utf8'));
    assert.match(await page.locator('#count').innerText(),new RegExp('^'+catalog.length+' / '+catalog.length));
    await page.locator('#search').fill('Ollama');
    const ollama=page.locator('.resource').filter({has:page.getByRole('heading',{name:'Ollama',exact:true})});
    await ollama.waitFor();
    assert.match(await ollama.innerText(),/Локальные модели/);
    await ollama.getByRole('button',{name:'Добавить в избранное'}).click();
    await page.reload();
    await page.getByRole('button',{name:/Избранное/}).first().click();
    assert.equal(await page.locator('.resource').count(),1);
    await page.getByRole('button',{name:/Все ресурсы/}).first().click();
    await page.locator('#subcategory').selectOption('Локальные модели');
    assert.equal(await page.locator('.resource').count(),2);
    await page.locator('#list').click();
    assert.equal(await page.locator('#grid').getAttribute('data-view'),'list');
    const imported=[{name:'Тест импорта',url:'https://example.org/resourcehub-local-test',category:'tools',subcategory:'Проверка',description:'<script>throw Error(1)</script>',source:'https://example.org/',logo:{url:'https://example.org/logo.png',source:'https://example.org/',rights:'Проверочный пример'},linkCheck:{status:'reachable',httpStatus:200}}];
    await page.locator('#file').setInputFiles({name:'import.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(imported))});
    await page.reload();
    await page.locator('#search').fill('Тест импорта');
    assert.equal(await page.locator('.resource').count(),1);
    assert.match(await page.locator('.resource').innerText(),/<script>/);
    assert.equal(await page.locator('.resource img').count(),0);
    assert.equal(await page.getByRole('link',{name:'Логотип'}).count(),1);
    const download=page.waitForEvent('download');await page.locator('#export').click();
    const exported=JSON.parse(await fs.readFile(await (await download).path(),'utf8'));
    assert.equal(exported.find(r=>r.name==='Тест импорта').logo.rights,'Проверочный пример');
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.locator('#count').isVisible());
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    console.log('Offline UI, filters, favorites, persistence, import/export, safe rendering: OK');
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
