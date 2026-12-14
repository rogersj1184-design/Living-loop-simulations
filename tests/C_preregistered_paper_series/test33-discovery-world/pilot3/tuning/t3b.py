B=dict(LEAN=True, LEAN_FOOD_TILES=10, LEAN_FOOD_GAIN=0.02, N_NUT=24, LEAN_LEN=25, N_STICK=24, SHELTER_R=2)
run('lean nostick cold', **B)
for wc,ev in ((0.005,1),(0.007,1),(0.008,2),(0.012,2)):
  run(f'snap every {ev} cold {wc}', COLD_SNAP_EVERY=ev, WIND_COLD=wc, **B)
for wc,ev in ((0.005,1),(0.007,1)):
  run(f'foodgain .03 snap every {ev} cold {wc}', COLD_SNAP_EVERY=ev, WIND_COLD=wc, LEAN_FOOD_GAIN=0.03, **{k:v for k,v in B.items() if k!='LEAN_FOOD_GAIN'})
