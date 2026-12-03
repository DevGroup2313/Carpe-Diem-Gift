"""1095 · Home's masthead stays on Home.

Found on 3 December 2026 while the Vesta page was made: pressing the day and night key (🌙 or ☀️) on any page but Home put
Home's masthead (the seal, "Carpe Diem", its date, the "Offline by design" notice and the line to the Guide) above that page,
until another page was opened. Changing the theme draws the seal again in the theme's colours (cdRenderHomeSeal), and that
function also marked the page as Home's (the class cd-hero, which shows the masthead) wherever she was. It now marks it only
while Home is shown on its own tab, as opening a page does (showSection); the seal is drawn again as before."""

OLD = 'function cdRenderHomeSeal(){try{document.body.classList.add("cd-hero");}catch(e){}'
NEW = ('function cdRenderHomeSeal(){try{var __hs=document.getElementById("section-home");'
       'if(!__hs||!__hs.classList.contains("hidden")){if(typeof homeUI==="undefined"||(homeUI.tab||"home")==="home")document.body.classList.add("cd-hero");}}catch(e){}')


def apply(p, full):
    p.rep(OLD, NEW)
