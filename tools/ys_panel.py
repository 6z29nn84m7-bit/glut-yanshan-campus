# -*- coding: utf-8 -*-
"""桂林理工大学雁山校区的可选工具面板。只为当前 Blender 会话注册。"""
bl_info={"name":"雁山校园 · 时间、天气与视角","author":"雁山校区场景","version":(1,3,0),"blender":(5,3,0),"location":"3D 视图 > N > 雁山","description":"控制本工程中的校园环境及相机","category":"3D View"}
import bpy,json
from math import sqrt
from bpy.types import Operator,Panel,Menu
from bpy.props import IntProperty,FloatProperty,StringProperty

TIME="时间 · 24小时"
WEATHER="天气 · 0晴 1阴 2雨 3雾"
WET="地面积水 · 额外"
LAMP="晚间灯光 · 倍率"
FOLIAGE="视口 · 精细植被"
LIFE="街景 · 行人与车辆"
RAIN="雨丝 · 强度"
OPTIONS=("晴天","阴天","下雨","雾天")
PRESETS=(("日出",6.67),("上午",9.38),("正午",12.64),("夕阳",17.98),("蓝调",19.16),("夜景",21.0))

FILM_KEY='雁山 · 影片联动'
DEMO_KEY='雁山 · 一日延时'
DEMO_TIMES=((1,6.22),(33,6.67),(106,9.38),(207,12.64),(344,17.98),(408,19.16),(480,21.46))

def demo(ob):
    ad=ob.animation_data if ob else None
    if ad and ad.action and ad.action.get(DEMO_KEY,False):
        return ad.action
    return None

def ctl(sc):
    ob=sc.get("雁山 · 控制器")
    if ob and TIME in ob:
        return ob
    return next((o for o in sc.objects if o.name.startswith("00  天气与时间") and WEATHER in o),None)

def cameras(sc):
    return sorted((o for o in sc.objects if o.type=='CAMERA' and o.get('雁山 · 编号')), key=lambda x:x.get('雁山 · 编号'))

def path(k):
    return '["'+k+'"]'

def update(c):
    ob=ctl(c.scene)
    if ob:
        ob.update_tag()
    c.view_layer.update()
    if c.screen:
        for a in c.screen.areas:
            if a.type in {'PROPERTIES','VIEW_3D','OUTLINER'}:
                a.tag_redraw()

def clock_label(h):
    minute=int(round(h*60))
    return f"{minute//60:02d}:{minute%60:02d}"

def fit_frame(area):
    sp=area.spaces.active
    rg={r.type:r for r in area.regions}
    if 'WINDOW' not in rg or not sp.region_3d:
        return
    win=rg['WINDOW']
    width=max(win.width,100)
    height=max(win.height,100)
    sidebar=rg['UI'].width if sp.show_region_ui and 'UI' in rg else 0
    toolbar=rg['TOOLS'].width if sp.show_region_toolbar and 'TOOLS' in rg else 0
    usable=max(width*.34,width-sidebar-toolbar)
    longside=max(width,height)
    scale=min(usable*.945,height*.91*16/9)/longside
    sp.region_3d.view_camera_zoom=min(120,max(-27,(2*sqrt(scale)-sqrt(2))*50))
    sp.region_3d.view_camera_offset=(min(.42,(sidebar-toolbar)/(4*scale*longside)),0.0)

def focus_panel():
    ctx=bpy.context
    if not ctx.screen or not ctl(ctx.scene) or not hasattr(bpy.types,'YS_PT_dashboard'):
        return None
    for area in ctx.screen.areas:
        if area.type!='VIEW_3D':
            continue
        ui=next((r for r in area.regions if r.type=='UI'),None)
        try:
            if ui:ui.active_panel_category="雁山"
        except (TypeError,RuntimeError,AttributeError):
            pass
        if area.spaces.active.region_3d.view_perspective=='CAMERA':
            fit_frame(area)
        area.tag_redraw()
    return None

def show_camera(c):
    if c.screen:
        for area in c.screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.camera=c.scene.camera
                sp.region_3d.view_perspective='CAMERA'
                sp.clip_end=max(sp.clip_end,32000)
                sp.overlay.show_overlays=False
                sp.show_region_ui=True
                fit_frame(area)

def in_film(ob):
    a=demo(ob)
    return bool(a and a.get(FILM_KEY))

def stop_playback(c):
    if c.screen and c.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)

def attach_film(c,cam):
    sc=c.scene
    ob=ctl(sc)
    if in_film(ob):return True
    if demo(ob):
        bpy.ops.ys.daycycle()
    ad=ob.animation_data
    if ad and (ad.action or ad.nla_tracks or any(f.data_path in {path(k) for k in (TIME,WEATHER,WET)} for f in ad.drivers)):
        return False
    stop_playback(c)
    sheet=json.loads(cam['影片时间表'])
    record={'cam':sc.camera.name if sc.camera else "",'range':[sc.frame_start,sc.frame_end,sc.frame_current],'preview':sc.use_preview_range,'control':[ob[TIME],ob[WEATHER],ob[WET]]}
    for start,end,h0,h1,w,wet in sheet:
        for frame,h in [(start,h0),(end,h1)]:
            ob[TIME]=float(h)
            ob[WEATHER]=int(w)
            ob[WET]=float(wet)
            for k in (TIME,WEATHER,WET):
                ob.keyframe_insert(data_path=path(k),frame=frame,group=FILM_KEY)
    a=ob.animation_data.action
    a.name=FILM_KEY
    a[DEMO_KEY]=True
    a[FILM_KEY]=json.dumps(record,ensure_ascii=False)
    beginnings={part[0] for part in sheet}
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:
                        p.interpolation='LINEAR' if int(p.co[0]) in beginnings and fc.data_path==path(TIME) else 'CONSTANT'
                    fc.update()
    sc.use_preview_range=False
    sc.frame_start=1
    sc.frame_end=int(sheet[-1][1])
    sc.camera=cam
    ob.update_tag()
    sc.frame_set(1)
    return True

def detach_film(c):
    sc=c.scene
    ob=ctl(sc)
    if not in_film(ob):return
    stop_playback(c)
    rec=json.loads(demo(ob)[FILM_KEY])
    ob.animation_data.action=None
    ob[TIME],ob[WEATHER],ob[WET]=rec['control']
    sc.frame_start,sc.frame_end,fr=rec['range']
    sc.use_preview_range=rec['preview']
    sc.camera=sc.objects.get(rec['cam']) or cameras(sc)[1]
    ob.update_tag()
    sc.frame_set(fr)

class YS_OT_set_condition(Operator):
    bl_idname="ys.set_condition"
    bl_label="设置校园环境"
    bl_description="调节场景时间或天气，可随时再用滑块微调"
    bl_options={'UNDO'}
    hour:FloatProperty(default=-1,min=-1,max=24)
    weather:IntProperty(default=-1,min=-1,max=3)
    def execute(self,c):
        ob=ctl(c.scene)
        if ob is None:
            return {'CANCELLED'}
        if in_film(ob):
            self.report({'WARNING'},"结束影片即可单独设定天气和时间")
            return {'CANCELLED'}
        if self.hour>=0:
            if demo(ob):
                self.report({'WARNING'},"先结束一日延时，即可手动设置时间")
                return {'CANCELLED'}
            ob[TIME]=float(self.hour)
        if self.weather>=0: ob[WEATHER]=int(self.weather)
        update(c)
        return {'FINISHED'}

class YS_OT_feature(Operator):
    bl_idname="ys.feature"
    bl_label="切换街景或植被"
    bl_description="精细树冠增加视口负载。F12 出图始终使用完整枝叶"
    bl_options={'UNDO'}
    feature:StringProperty(default="")
    def execute(self,c):
        ob=ctl(c.scene)
        if ob is None or self.feature not in {FOLIAGE,LIFE}:
            return {'CANCELLED'}
        ob[self.feature]=int(not ob[self.feature])
        update(c)
        return {'FINISHED'}

class YS_OT_shot(Operator):
    bl_idname="ys.shot"
    bl_label="切换校园机位"
    bl_description="切换场景的活动相机，按 F12 可渲染该视角"
    bl_options={'UNDO'}
    number:IntProperty(default=2,min=-1)
    step:IntProperty(default=0,min=-1,max=1)
    def execute(self,c):
        sc=c.scene
        cams=cameras(sc)
        if not cams:return {'CANCELLED'}
        if self.number==-1:
            detach_film(c)
            show_camera(c)
            update(c)
            return {'FINISHED'}
        if self.step:
            before=cams.index(sc.camera) if sc.camera in cams else 0
            cam=cams[(before+self.step)%len(cams)]
        elif self.number==0:
            cam=sc.camera
        else:
            cam=next((o for o in cams if o['雁山 · 编号']==self.number),None)
        if not cam:return {'CANCELLED'}
        if self.number!=0:
            if cam.get("雁山 · 影片"):
                if not attach_film(c,cam):
                    self.report({'WARNING'},"已有环境关键帧，影片未覆盖原动画")
                    return {'CANCELLED'}
            else:detach_film(c)
        sc.camera=cam
        if cam.get("雁山 · 漫游") and self.number!=0:
            sc.frame_set(sc.frame_start)
        show_camera(c)
        update(c)
        return {'FINISHED'}

class YS_OT_preview(Operator):
    bl_idname="ys.preview"
    bl_label="切换显示模式"
    bl_description="渲染预览显示环境光和材质，实体视图适合编辑与播放相机动画"
    rendered:IntProperty(default=1,min=0,max=1)
    def execute(self,c):
        if c.area and c.area.type=='VIEW_3D':
            space=c.area.spaces.active
            space.shading.use_scene_world_render=True
            space.shading.use_scene_lights_render=True
            space.shading.type='RENDERED' if self.rendered else 'SOLID'
            if self.rendered:
                space.shading.use_compositor='CAMERA'
            c.area.tag_redraw()
            return {'FINISHED'}
        return {'CANCELLED'}

class YS_OT_daycycle(Operator):
    bl_idname="ys.daycycle"
    bl_label="一日延时"
    bl_description="创建或离开从清晨到夜晚的时间动画，保留天气选择。已有环境动画时不改动"
    bl_options={'UNDO'}
    def execute(self,c):
        sc=c.scene
        ob=ctl(sc)
        if not ob:return {'CANCELLED'}
        if in_film(ob):return {'CANCELLED'}
        a=demo(ob)
        if a:
            if c.screen and c.screen.is_animation_playing:
                bpy.ops.screen.animation_cancel(restore_frame=False)
            start=float(a.get("初始时间",9.38))
            origin=int(a.get("初始帧",sc.frame_start))
            ob.animation_data.action=None
            ob[TIME]=start
            sc.frame_set(origin)
            update(c)
            self.report({'INFO'},"已恢复原来的时间和帧位置")
            return {'FINISHED'}
        data=ob.animation_data
        if data and (data.action or data.nla_tracks or any(f.data_path==path(TIME) for f in data.drivers)):
            self.report({'WARNING'},"控制器上已有动画，已保留原关键帧")
            return {'CANCELLED'}
        start=ob[TIME]
        origin=sc.frame_current
        for fr,hr in DEMO_TIMES:
            ob[TIME]=float(hr)
            ob.keyframe_insert(data_path=path(TIME),frame=fr,group=DEMO_KEY)
        action=ob.animation_data.action
        action.name=DEMO_KEY
        action[DEMO_KEY]=True
        action["初始时间"]=float(start)
        action["初始帧"]=int(origin)
        sc.frame_set(1)
        update(c)
        self.report({'INFO'},"拖动帧或播放时间轴，可随时切换天气")
        return {'FINISHED'}

QUALITY=((1280,720,12,.075),(2560,1440,32,.045),(3840,2160,64,.027))
class YS_OT_quality(Operator):
    bl_idname="ys.quality"
    bl_label="切换出图尺寸与采样"
    bl_description="为当前场景设置 F12 分辨率和 Cycles 采样，不修改系统偏好"
    bl_options={'UNDO'}
    mode:IntProperty(min=0,max=2,default=1)
    def execute(self,c):
        s=c.scene
        x,y,spp,threshold=QUALITY[self.mode]
        s.render.resolution_x=x
        s.render.resolution_y=y
        s.render.resolution_percentage=100
        s.cycles.samples=spp
        s.cycles.adaptive_threshold=threshold
        return {'FINISHED'}

class YS_OT_keys(Operator):
    bl_idname="ys.keys"
    bl_label="记录环境关键帧"
    bl_description="在当前帧只记录时间、天气、路面积水、雨量与灯光，使用时间轴编辑"
    bl_options={'UNDO'}
    def execute(self,c):
        ob=ctl(c.scene)
        if not ob:return {'CANCELLED'}
        if demo(ob):
            self.report({'WARNING'},"先结束一日延时，再记录自己的环境动画")
            return {'CANCELLED'}
        fr=c.scene.frame_current
        for k in (TIME,WEATHER,WET,LAMP,RAIN):
            ob.keyframe_insert(data_path=path(k),frame=fr,group="雁山 · 环境")
        self.report({'INFO'},f"已在第 {fr} 帧记录环境")
        return {'FINISHED'}

class YS_MT_views(Menu):
    bl_idname="YS_MT_views"
    bl_label="雁山校园机位"
    def draw(self,c):
        row=self.layout.row()
        allcams=cameras(c.scene)
        count=(len(allcams)+1)//2
        for j,o in enumerate(allcams):
            if j%count==0:
                layout=row.column(align=True)
            i=o['雁山 · 编号']
            layout.operator("ys.shot",text=o.name,icon='PLAY' if o.get("雁山 · 漫游") or o.get("雁山 · 影片") else 'CAMERA_DATA',depress=c.scene.camera==o).number=i

class YS_PT_dashboard(Panel):
    bl_idname="YS_PT_dashboard"
    bl_label="雁山校园"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='雁山'
    bl_order=-100
    @classmethod
    def poll(cls,c):
        return c.scene and ctl(c.scene) is not None
    def draw(self,c):
        sc=c.scene
        ob=ctl(sc)
        lay=self.layout
        lay.use_property_split=False
        lay.use_property_decorate=False
        h=ob[TIME]
        w=int(ob[WEATHER])
        screening=in_film(ob)
        row=lay.row()
        row.label(text=clock_label(h),icon='TIME')
        row.label(text=OPTIONS[w],icon=('LIGHT_SUN','WORLD','MOD_PARTICLES','MOD_FLUIDSIM')[w])
        b=lay.column(align=True)
        r=b.row(align=True);r.scale_y=1.3;r.enabled=not screening
        for i,text in enumerate(OPTIONS):
            r.operator("ys.set_condition",text=text,depress=w==i).weather=i
        timed=bool(demo(ob))
        r=lay.row(align=True)
        r.enabled=not timed
        r.prop(ob,path(TIME),text="时间",slider=True)
        b=lay.column(align=True)
        b.enabled=not timed
        for group in (PRESETS[:3],PRESETS[3:]):
            row=b.row(align=True);row.scale_y=1.05
            for title,val in group:
                row.operator("ys.set_condition",text=title,depress=abs(h-val)<.008).hour=val
        lay.separator(factor=.58)
        b=lay.column(align=True)
        if w==2:
            b.prop(ob,path(RAIN),text="雨丝",slider=True)
            b.label(text="雨天自动打湿地面",icon='INFO')
        else:
            wetrow=b.row(align=True);wetrow.enabled=not screening
            wetrow.prop(ob,path(WET),text="雨后积水",slider=True)
        b.prop(ob,path(LAMP),text="夜灯亮度",slider=True)
        lay.separator(factor=.87)
        obcam=sc.camera
        title=obcam.name.split('|')[0].strip() if obcam else "选择相机"
        row=lay.row(align=True)
        row.scale_y=1.25
        row.operator("ys.shot",text="",icon='REW').step=-1
        row.menu("YS_MT_views",text=title)
        row.operator("ys.shot",text="",icon='FF').step=1
        r=lay.row(align=True)
        r.operator("ys.shot",text="取景",icon='VIEW_CAMERA').number=0
        r.operator("ys.shot",text="飞越校园",icon='PLAY').number=25
        r.operator("ys.shot",text="飞入中庭",icon='PLAY').number=40
        r=lay.row(align=True)
        r.operator("ys.shot",text="结束影片" if screening else "展示影片",icon='SEQUENCE',depress=screening).number=-1 if screening else 41
        if not screening:
            r.operator('ys.daycycle',text='结束延时' if timed else '一日延时',icon='TIME',depress=timed)
            rec=r.row(align=True);rec.enabled=not timed
            rec.operator("ys.keys",text="关键帧",icon='KEY_HLT')
        else:
            r.label(text="片长 1 分 18 秒",icon='TIME')
        if timed or (obcam and obcam.get("雁山 · 漫游")):
            r=lay.row(align=True)
            r.prop(sc,"frame_current",text="帧")
            r.operator('screen.animation_play',text='暂停' if c.screen.is_animation_playing else '播放',icon='PAUSE' if c.screen.is_animation_playing else 'PLAY')
        lay.separator(factor=.63)
        row=lay.row(align=True)
        row.operator("ys.preview",text="实体",icon='SHADING_SOLID',depress=c.space_data.shading.type=='SOLID').rendered=0
        row.operator("ys.preview",text="看光照",icon='SHADING_RENDERED',depress=c.space_data.shading.type=='RENDERED').rendered=1
        r=lay.row(align=True)
        for k,text in [(FOLIAGE,'精细树冠'),(LIFE,'校园人车')]:
            r.operator("ys.feature",text=text,depress=bool(ob[k])).feature=k
        lay.separator(factor=.42)
        r=lay.row(align=True)
        for i,title in enumerate(('720p','1440p','精细 4K')):
            x,y,spp,_=QUALITY[i]
            active=(x,y,spp,100)==(sc.render.resolution_x,sc.render.resolution_y,sc.cycles.samples,sc.render.resolution_percentage)
            r.operator("ys.quality",text=title,depress=active).mode=i
        r=lay.row()
        r.scale_y=1.27
        r.operator("render.render",text="渲染当前画面   F12",icon="RENDER_STILL")
        if c.space_data.shading.type=='SOLID':
            lay.label(text="实体色调为快速示意",icon="INFO")
        else:
            lay.label(text="雾与光晕以出图为准",icon="INFO")

class YS_PT_item(Panel):
    bl_idname="YS_PT_item"
    bl_label="雁山校园"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Item'
    bl_order=-101
    @classmethod
    def poll(cls,c):
        return YS_PT_dashboard.poll(c)
    def draw(self,c):
        YS_PT_dashboard.draw(self,c)

classes=(YS_OT_set_condition,YS_OT_feature,YS_OT_shot,YS_OT_preview,YS_OT_daycycle,YS_OT_quality,YS_OT_keys,YS_MT_views,YS_PT_dashboard,YS_PT_item)
def register():
    for cls in reversed(classes):
        existing=getattr(bpy.types,cls.__name__,None)
        if existing:
            try:bpy.utils.unregister_class(existing)
            except RuntimeError:pass
    for cls in classes:bpy.utils.register_class(cls)
    if bpy.context.screen:
        for a in bpy.context.screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.show_region_ui=True
                a.tag_redraw()
        if not bpy.app.background and not bpy.app.timers.is_registered(focus_panel):
            bpy.app.timers.register(focus_panel,first_interval=.85)
    print("雁山校园 | 控制面板已在当前会话注册。")
def unregister():
    if bpy.app.timers.is_registered(focus_panel):
        bpy.app.timers.unregister(focus_panel)
    for cls in reversed(classes):
        existing=getattr(bpy.types,cls.__name__,None)
        if existing:bpy.utils.unregister_class(existing)
if __name__=="__main__":
    register()
