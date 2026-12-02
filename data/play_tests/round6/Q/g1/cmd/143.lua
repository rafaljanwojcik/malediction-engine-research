function spots(tname, rng, x0,x1,z0,z1,st)
  local uid=State.current_activation.unit_id
  local me=State.units[uid]
  local tid,t=U(tname)
  local tr=Movement.base_radius_of(t)
  local mr=Movement.base_radius_of(me)
  local tp=t.position
  local tx,tz=tp.x or tp[1], tp.z or tp[3]
  local out={}
  for z=z0,z1,st do for x=x0,x1,st do
    local ok,r=pcall(Movement.validate_move,uid,{x,1.1,z})
    if ok and r and r.valid then
      local d=math.sqrt((x-tx)^2+(z-tz)^2)-tr-mr
      if d<=rng then
        local okl,l=pcall(Movement.has_los_to_base,{x=x,y=1.1,z=z},{x=tx,y=1.1,z=tz},tr,{uid,tid})
        if okl and l and l.clear then out[#out+1]=string.format("(%.1f,%.1f)%.1f",x,z,d) end
      end
    end
  end end
  p(#out.." spots: "..table.concat(out," "))
end
act_('citadel_crossbowman_14') C.buf={} spots('countess',8,-8,-2,-4,6,0.5)