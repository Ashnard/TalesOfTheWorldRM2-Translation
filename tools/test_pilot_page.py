"""Check the generated local review in headless Edge with a temporary profile."""
import subprocess
import tempfile
from pathlib import Path

page = Path("docs/es-419/piloto/revision.html").resolve()
test = """
<script>
window.onload=()=>{
 const check=(x)=>{if(!x)throw Error("check failed")};
 check(all.length===120 && new Set(all.map(r=>r.id)).size===120);
 check([...document.images].every(im=>im.naturalWidth>0));
 for (const [i,n] of [120,40,20,20,15,15,10].entries()){
  part.selectedIndex=i; part.onchange();check(all.filter(a=>!a.hidden).length===n);
 }
 part.selectedIndex=0;q.value="cv25_03.018";q.oninput();
 check(all.filter(a=>!a.hidden).length===1);
 const field=document.getElementById(q.value).querySelector("input");
 field.value="cambiar ñ";field.dispatchEvent(new Event("input",{bubbles:true}));
 check(button.textContent.endsWith("(1)"));
 let blob;URL.createObjectURL=b=>{blob=b;return "#"};
 HTMLAnchorElement.prototype.click=function(){check(this.download==="notas-piloto.txt")};
 button.click();check(blob.size===new Blob(["cv25_03.018\\tcambiar ñ"]).size);
 document.body.dataset.result="passed";
};
</script>"""
edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
with tempfile.TemporaryDirectory(dir="work", ignore_cleanup_errors=True) as tmp:
    probe = Path(tmp, "test.html").resolve()
    probe.write_text(page.read_text(encoding="utf8").replace("<title>", f'<base href="{page.as_uri()}"><title>')
                     + test, encoding="utf8")
    r = subprocess.run([str(edge), "--headless", "--no-first-run", "--disable-background-networking",
                        f"--user-data-dir={probe.parent / 'profile'}", "--dump-dom", probe.as_uri()],
                       capture_output=True, timeout=45, check=True)
    assert b'data-result="passed"' in r.stdout, r.stderr[-500:]
    print("120 IDs, six filters, search, local images and note export passed")
