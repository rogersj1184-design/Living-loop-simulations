B=dict(LEAN=True, LEAN_FOOD_TILES=10, LEAN_FOOD_GAIN=0.02, N_NUT=24, LEAN_LEN=25)
for ns in (14,24):
  for R in (1,2):
    for wc,ev in ((0.01,2),(0.015,3),(0.02,3)):
      run(f'sticks {ns} R {R} snap every {ev} cold {wc}', N_STICK=ns, SHELTER_R=R, COLD_SNAP_EVERY=ev, WIND_COLD=wc, **B)
