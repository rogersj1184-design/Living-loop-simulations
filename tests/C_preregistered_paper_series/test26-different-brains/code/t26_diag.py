import sys, numpy as np, collections, t26_brains as B, living_loop_t17 as L
kind=sys.argv[1]; p=np.load(sys.argv[2])
np.set_printoptions(precision=2, suppress=True, linewidth=220)
for s in range(26001,26009):
    cls=B.make_cls(kind,p,B.pillars_for("FULL"))
    log=[]
    class K(cls):
        def policy(self, ctx):
            a=super().policy(ctx)
            if self.phase=="life":
                log.append((self.life_steps,a,L.tile_at(self._t,self.x,self.y),round(self.battery,2),round(self.temp,2),round(self.damage,2), int((self.known==B.FOOD).sum())))
            return a
        def step(self,tiles,comp):
            self._t=tiles; return super().step(tiles,comp)
    r=L.run_one(B.DIALS,s,"survivable",agent_cls=K)
    acts=collections.Counter(x[1] for x in log); onfood=np.mean([x[2]==B.FOOD for x in log])
    print(s,r["death"],r["life_steps"],"eats",r["eats"],"acts",dict(sorted(acts.items())),"onfood",round(onfood,2),"known food", [x[6] for x in log[::50]])
    print("   last:",log[-6:])
if kind=="B": print(p)
