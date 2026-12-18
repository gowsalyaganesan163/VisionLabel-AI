(() => {
  const data = JSON.parse(document.getElementById("annotation-data").textContent);
  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  const img = new Image();
  const objects = data.objects || [];
  let selected = -1, drawing = false, start = null, scale = 1;

  img.onload = () => {
    const maxWidth = Math.min(1100, document.querySelector(".canvas-wrap").clientWidth - 8);
    scale = Math.min(1, maxWidth / img.naturalWidth);
    canvas.width = Math.round(img.naturalWidth * scale);
    canvas.height = Math.round(img.naturalHeight * scale);
    draw(); renderList();
  };
  img.src = `/image/uploads/${encodeURIComponent(data.stored_filename)}`;

  function draw() {
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.drawImage(img,0,0,canvas.width,canvas.height);
    objects.forEach((o,i) => {
      const x=o.x1*scale,y=o.y1*scale,w=(o.x2-o.x1)*scale,h=(o.y2-o.y1)*scale;
      ctx.lineWidth = i===selected ? 3 : 2;
      ctx.strokeStyle = i===selected ? "#ffb020" : "#20c878";
      ctx.fillStyle = "rgba(32,200,120,.08)";
      ctx.fillRect(x,y,w,h); ctx.strokeRect(x,y,w,h);
      ctx.font="bold 13px sans-serif";
      const label=`${o.label} ${(Number(o.confidence)||0).toFixed(2)}`;
      ctx.fillStyle=i===selected?"#ffb020":"#20c878";
      ctx.fillRect(x,Math.max(0,y-20),ctx.measureText(label).width+10,20);
      ctx.fillStyle="#102018";ctx.fillText(label,x+5,Math.max(14,y-6));
    });
    if(drawing && start && pointer) {
      ctx.strokeStyle="#ff8a00";ctx.lineWidth=2;ctx.setLineDash([5,4]);
      ctx.strokeRect(start.x,start.y,pointer.x-start.x,pointer.y-start.y);ctx.setLineDash([]);
    }
  }
  let pointer=null;
  function point(e){const r=canvas.getBoundingClientRect();return {x:(e.clientX-r.left)*canvas.width/r.width,y:(e.clientY-r.top)*canvas.height/r.height};}
  function hit(p){for(let i=objects.length-1;i>=0;i--){let o=objects[i];if(p.x>=o.x1*scale&&p.x<=o.x2*scale&&p.y>=o.y1*scale&&p.y<=o.y2*scale)return i;}return -1;}
  canvas.addEventListener("pointerdown",e=>{pointer=point(e);selected=hit(pointer);if(selected<0){drawing=true;start=pointer;}renderList();draw();});
  canvas.addEventListener("pointermove",e=>{if(!drawing)return;pointer=point(e);draw();});
  canvas.addEventListener("pointerup",e=>{
    if(!drawing)return;pointer=point(e);drawing=false;
    const x1=Math.min(start.x,pointer.x)/scale,y1=Math.min(start.y,pointer.y)/scale;
    const x2=Math.max(start.x,pointer.x)/scale,y2=Math.max(start.y,pointer.y)/scale;
    if(x2-x1>4&&y2-y1>4){objects.push({label:"new_object",confidence:1,x1,y1,x2,y2});selected=objects.length-1;}
    start=null;renderList();draw();
  });
  function renderList(){
    document.getElementById("count").textContent=`${objects.length} total`;
    const list=document.getElementById("objectList");list.innerHTML="";
    objects.forEach((o,i)=>{
      const row=document.createElement("div");row.className="object-item"+(i===selected?" active":"");
      const input=document.createElement("input");input.className="form-control form-control-sm";input.value=o.label;
      input.setAttribute("aria-label","Object label");
      input.addEventListener("input",()=>{o.label=input.value;draw();});
      row.append(input);
      const meta=document.createElement("div");meta.className="object-meta";
      meta.textContent=`Confidence: ${Number(o.confidence||0).toFixed(2)} · [${Math.round(o.x1)}, ${Math.round(o.y1)}, ${Math.round(o.x2)}, ${Math.round(o.y2)}]`;
      row.append(meta);row.addEventListener("click",()=>{selected=i;renderList();draw();});
      list.append(row);
    });
  }
  document.getElementById("deleteBtn").addEventListener("click",()=>{if(selected>=0){objects.splice(selected,1);selected=-1;renderList();draw();}});
  document.getElementById("saveBtn").addEventListener("click",async()=>{
    const btn=document.getElementById("saveBtn");btn.disabled=true;btn.textContent="Saving…";
    try{
      const res=await fetch(`/api/annotation/${data.id}`,{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({objects,description:document.getElementById("description").value})});
      if(!res.ok)throw new Error("Save failed");
      btn.textContent="Saved ✓";setTimeout(()=>{btn.textContent="Save changes";btn.disabled=false;},1200);
    }catch(err){alert(err.message);btn.textContent="Save changes";btn.disabled=false;}
  });
})();
