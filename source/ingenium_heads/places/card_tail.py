# card_tail.py (read by the cards' scenes): meshes, the photographed place's own light, a level eye, the render in linear light
def finish_card(hdr, face_az, tangents, size, box, outn, samples, which, eye_z, shadow_z=None, hold_water=False, slope=None, lens=1.0):
    X0, X1, Y0, Y1 = tangents; FW_, FH_ = size
    for mat, bm in BMS.items():
        me = bpy.data.meshes.new(mat); bm.to_mesh(me); bm.free(); me.materials.append(M[mat]); ob = bpy.data.objects.new(mat, me); COLL.objects.link(ob)
        if mat in ("flame_", "glow_"): ob.visible_shadow = False
    BMS.clear(); tick("meshes")
    def plane(nm, z, mat):
        me = bpy.data.meshes.new(nm); sx, sy = slope or (0.0, 0.0); q = [(-600, -5), (600, -5), (600, 1200), (-600, 1200)] if nm == 'hold' else [(ANCHOR[0] - 26, ANCHOR[1] - 14), (ANCHOR[0] + 14, ANCHOR[1] - 14), (ANCHOR[0] + 14, ANCHOR[1] + 3.2), (ANCHOR[0] - 26, ANCHOR[1] + 3.2)]; me.from_pydata([(x, y, z + sx * (x - ANCHOR[0]) + sy * (y - ANCHOR[1])) for x, y in q], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new(nm, me); COLL.objects.link(o); me.materials.append(mat); return o
    if hold_water: plane("hold", 0.0, L.mat_flat("wh", (0.02, 0.03, 0.03))).is_holdout = True
    if shadow_z is not None: pl = plane("ground_sh", shadow_z, L.mat_flat("gr_", (0.08, 0.11, 0.035), rough=1.0)); pl.is_shadow_catcher = True
    world = bpy.data.worlds.new("w"); SC.world = world; world.use_nodes = True; wn = world.node_tree; wn.nodes.clear(); wout = wn.nodes.new("ShaderNodeOutputWorld"); bg = wn.nodes.new("ShaderNodeBackground"); wn.links.new(bg.outputs[0], wout.inputs[0])
    if which == "day":
        tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.radians(face_az - 90.0)); wn.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); tx = wn.nodes.new("ShaderNodeTexEnvironment"); tx.image = bpy.data.images.load(hdr); wn.links.new(mp.outputs[0], tx.inputs["Vector"]); wn.links.new(tx.outputs["Color"], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    else: bg.inputs[0].default_value = (0, 0, 0, 1)
    for i, (p, e, c, sz) in enumerate(LIGHTS if which != "day" else []): lt = bpy.data.lights.new("l%d" % i, "POINT"); lt.energy = e; lt.color = c; lt.shadow_soft_size = sz; lo = bpy.data.objects.new("l%d" % i, lt); COLL.objects.link(lo); lo.location = p
    cam = bpy.data.cameras.new("cam"); cam.clip_start = 0.5; cam.clip_end = 4000; co = bpy.data.objects.new("cam", cam); COLL.objects.link(co); SC.camera = co; co.location = (0, 0, eye_z); co.rotation_euler = (math.radians(90), 0, 0)
    cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan((X1 - X0) / 2 / lens); cam.shift_x = ((X0 + X1) / 2) / (X1 - X0); cam.shift_y = ((Y0 + Y1) / 2) / (X1 - X0)
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = FW_, FH_, 100; SC.render.use_border = SC.render.use_crop_to_border = True; SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = (box[0] + 0.25) / FW_, (box[1] + 0.25) / FW_, (FH_ - box[3] + 0.25) / FH_, (FH_ - box[2] + 0.25) / FH_
    SC.render.engine = "CYCLES"; cy = SC.cycles; cy.device = "CPU"; cy.samples = samples; cy.filter_width = 1.15; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.015; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 8.0
    SC.render.film_transparent = True; SC.view_settings.view_transform = "Raw"; SC.render.image_settings.file_format = "OPEN_EXR"; SC.render.image_settings.color_mode = "RGBA"; SC.render.image_settings.color_depth = "16"; SC.render.threads_mode = "FIXED"; SC.render.threads = int(os.environ.get("THREADS", "4"))
    SC.render.filepath = outn[:-4] + ".exr"; tick("render"); bpy.ops.render.render(write_still=True); tick("rendered"); im = bpy.data.images.load(outn[:-4] + ".exr"); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); np.save(outn, a.reshape(h, w, 4)[::-1].astype(np.float16)); os.remove(outn[:-4] + ".exr"); print("SAVED", (h, w), "brightest", a.max())
def tint_models(objs, hue, sat, val):
    seen = set()
    for o in objs:
        for ms in o.material_slots:
            if not ms.material or ms.material.name in seen: continue
            seen.add(ms.material.name); t = ms.material.node_tree
            for n_ in [n_ for n_ in t.nodes if n_.type == "TEX_IMAGE" and n_.image and "_diff" in n_.image.filepath and "alpha" not in n_.image.filepath]:
                h_ = t.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Hue"].default_value, h_.inputs["Saturation"].default_value, h_.inputs["Value"].default_value = hue, sat, val; tos = [l.to_socket for l in n_.outputs["Color"].links]; t.links.new(n_.outputs["Color"], h_.inputs["Color"]); [t.links.new(h_.outputs["Color"], q) for q in tos]
def grass_clumps(hide, height=0.34, hue=0.488, sat=1.05, val=2.5):
    gr = L.load_model("grass_medium_01", ["grass_medium_01_tall_a_LOD1", "grass_medium_01_tall_b_LOD1", "grass_medium_01_mid_a_LOD1", "grass_medium_01_mid_b_LOD1"], hide); bpy.context.view_layer.update(); gr = [o for o in gr if o.type == "MESH"]
    for o in gr: o.data.transform(Matrix.Scale(height / max(0.01, o.dimensions.z), 4)); o.data.update()
    tint_models(gr, hue, sat, val); return coll_of("src_grass_c", gr), len(gr)

def figure_at(mat, x, y, z, h, pose=None, turn=0.0):
    """the kit's draped figure set at any height (its own robe is drawn at the ground whatever height it is given)"""
    global BMS
    keep = BMS; BMS = {}; figure(mat, 0.0, 0.0, 0.0, h, None, pose); new = BMS; BMS = keep
    for m_, bm_ in new.items():
        bm_.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z")); me = bpy.data.meshes.new("t"); bm_.to_mesh(me); bm_.free(); bm_of(m_).from_mesh(me); bpy.data.meshes.remove(me)
