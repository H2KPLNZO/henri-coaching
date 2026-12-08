(function(){
  var st={envie:null,bal:null};
  var zones={"oui-plus":["z-genie","Zone de génie : je garde."],"non-plus":["z-excellence","Zone d'excellence : je transmets."],"oui-moins":["z-investissement","Zone d'investissement : je fais ou je collabore, selon ma réserve."],"non-moins":["z-epuisement","Zone d'épuisement : je me sépare."]};
  var res=document.getElementById("result");
  document.querySelectorAll(".seg button").forEach(function(b){
    b.addEventListener("click",function(){
      st[b.dataset.k]=b.dataset.v;
      document.querySelectorAll('.seg button[data-k="'+b.dataset.k+'"]').forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});
      document.querySelectorAll(".zone").forEach(function(z){z.classList.remove("on")});
      if(st.envie&&st.bal){var z=zones[st.envie+"-"+st.bal];document.getElementById(z[0]).classList.add("on");res.textContent=z[1];}
    });
  });
})();
