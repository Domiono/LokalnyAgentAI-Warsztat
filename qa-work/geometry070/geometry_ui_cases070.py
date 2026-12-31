"""Fresh synthetic forms for actual desktop and Android UI tests. Geometry only."""
CASES={
    'bored-box':dict(parts=[
        dict(form='box',op='base',dimensions_cm=[40,40,40],center_cm=[0,0,0]),
        dict(form='cylinder',op='difference',dimensions_cm=[50,7,7],center_cm=[0,0,0])],
        material=[37,52,63,12,70],min_cm=[-20,-20,-20],max_cm=[20,20,20],
        holes=1,checks=[dict(origin_cm=[0,0,50],clear=True,distance_cm=0)]),
    'offset-ball':dict(parts=[
        dict(form='box',op='base',dimensions_cm=[40,40,40],center_cm=[0,0,0]),
        dict(form='sphere',op='union',dimensions_cm=[12,0,0],center_cm=[18,0,0])],
        material=[37,52,63,12,70],min_cm=[-20,-20,-20],max_cm=[30,20,20],
        holes=0,checks=[dict(origin_cm=[0,0,50],clear=False,distance_cm=30)])
}
