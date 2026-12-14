/* The visual viewport is measured, not inferred from a device model. */
(()=>{const root=document.documentElement;const vv=window.visualViewport;let raf=0;
 function sync(){cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>{if(vv&&Math.abs(vv.scale-1)<.01&&vv.height>0){root.style.setProperty('--visible-height',vv.height+'px')}else{root.style.removeProperty('--visible-height')}})}
 sync();window.addEventListener('resize',sync);window.addEventListener('pageshow',sync);vv?.addEventListener('resize',sync);
})();
if('serviceWorker' in navigator){window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'}).catch(error=>console.warn('RDR2 offline:',error)));}
