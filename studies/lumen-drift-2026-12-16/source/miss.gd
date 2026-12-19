extends SceneTree
func _initialize():
    run.call_deferred()
func tap(code):
    for down in [true,false]:
        var e=InputEventKey.new()
        e.keycode=code
        e.physical_keycode=code
        e.pressed=down
        Input.parse_input_event(e)
        Input.flush_buffered_events()
func run():
    var g=load("res://main.tscn").instantiate()
    root.add_child(g)
    current_scene=g
    await physics_frame
    var out=OS.get_environment("CLIP_PATH")
    var movie=not out.is_empty()
    var f
    if movie:f=FileAccess.open(out,FileAccess.WRITE)
    var lane=1
    var hp=3
    var score=0
    var tick=0
    var phase="READY"
    for i in (1200 if movie else 1700):
        if i in [1200,1620,1650]:
            tap(KEY_R)
            lane=1
            hp=3
            score=0
            tick=0
            phase="READY"
        if i in [90,1210,1630]:
            tap(KEY_ENTER)
            phase="PLAY"
        if i in [141,510,635,990,1460]:
            if i != 141:tap(KEY_LEFT)
            lane=maxi(0,lane-1)
        if i in [263,385,881,900,1340,1640]:
            tap(KEY_RIGHT)
            lane=mini(2,lane+1)
        if phase=="PLAY":
            tick+=1
            if tick%120==0:
                var target=[0,1,2,1,0,1,2,1][int(tick/120)-1]
                if lane==target: score+=1
                else: hp-=1
                if hp<=0: phase="LOST"
                elif tick==960: phase="WON"
        if movie:await RenderingServer.frame_post_draw
        else:await physics_frame
        var got=[g.tick,g.lane,g.score,g.hp,g.phase]
        var want=[tick,lane,score,hp,phase]
        print("TRACE ",i," ",got)
        if got!=want:
            printerr("REPLAY-FAIL frame ",i," expected [tick,lane,score,hp,phase] ",want," received ",got)
            quit(1)
            return
        if movie:
            var im=root.get_texture().get_image()
            im.convert(Image.FORMAT_RGB8)
            f.store_buffer(im.get_data())
    if movie:f.close()
    quit()
