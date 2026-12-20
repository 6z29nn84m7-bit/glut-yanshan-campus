# 桂林理工大学 · 雁山校区

[**在线漫游**](https://yanshan.yongliangfeichangmian.site/)　·　[**下载 Blender 完整模型（约 128 MB）**](https://github.com/6z29nn84m7-bit/glut-yanshan-campus/releases/download/v1.0.0/GLUT-Yanshan-Blender-5.3-v1.0.0.zip)　·　[版本说明](https://github.com/6z29nn84m7-bit/glut-yanshan-campus/releases/tag/v1.0.0)　·　[机位与操作指南](docs/guide.txt)

从南大门沿立德路进入校园，在图书馆东侧看桂工草坪，再沿景观水轴走到飞雁湖。这个 Blender 5.3 工程将校园建筑、道路、植物与周围峰林放在同一个可编辑的三维场景里。切换时间与天气，可以从同一机位观察日照、窗灯和雨后地面的变化。

[![从东北侧俯瞰雁山校区图书馆，远处是桂林峰林](images/library.jpg)](https://yanshan.yongliangfeichangmian.site/#library)

## 在浏览器里逛校园

点击图片即可前往对应地点。拖动旋转视角，用滚轮缩放，右键拖动平移。手机上可用双指缩放或平移。网页使用轻量化模型，支持地点搜索、自动漫游、建造演示和 40 秒短片《风起雁山》。

| [![南大门雨夜](images/gate.jpg)](https://yanshan.yongliangfeichangmian.site/#south) | [![图书馆中庭](images/atrium.jpg)](https://yanshan.yongliangfeichangmian.site/#room31) |
|:---:|:---:|
| [南大门 · 雨夜](https://yanshan.yongliangfeichangmian.site/#south) | [图书馆 · 中庭环廊](https://yanshan.yongliangfeichangmian.site/#room31) |
| [![飞雁湖白桥](images/lake.jpg)](https://yanshan.yongliangfeichangmian.site/#lake) | [![校园全景](images/campus.jpg)](https://yanshan.yongliangfeichangmian.site/#all) |
| [飞雁湖 · 三孔白桥](https://yanshan.yongliangfeichangmian.site/#lake) | [雁山校区 · 鸟瞰](https://yanshan.yongliangfeichangmian.site/#all) |

## 在 Blender 中打开

1. 在 [Releases](https://github.com/6z29nn84m7-bit/glut-yanshan-campus/releases/latest) 的 **Assets** 中下载 `GLUT-Yanshan-Blender-5.3-v1.0.0.zip` 并完整解压。GitHub 的 **Code → Download ZIP** 仅含说明、脚本、预览图和地理数据，模型单独随版本发布。可用 [SHA-256](SHA256SUMS.txt) 校验下载。
2. 在 Blender 5.3 中打开 `桂林理工大学_雁山校区.blend`。工程已打包三张天空贴图，直接打开即可编辑和渲染。发布包已用 Blender 5.3.1 测试。
3. 如需中文控制面板，Windows 上双击 `打开雁山校园.cmd`，在三维视图按 **N → 雁山**。也可在脚本工作区选择内置文本 `雁山控制台.py`，检查后按 **Alt + P** 运行。[查看面板源码](tools/ys_panel.py)
4. 在「雁山」面板选择机位，尝试晴、阴、雨、雾，或将时间调到 18 时看夕照。先用 720p 试光，按 **F12** 渲染。

| 机位 | 推荐观察内容 |
|---|---|
| 01、08、09 | 自东向西的全景、南门中轴、北向总图 |
| 02、10、22 | 图书馆鸟瞰、正面台阶和西南角 |
| 03、07、13、17 | 两座校门、湖上白桥和飞雁亭 |
| 25、40 | 飞越校园和飞入中庭的可编辑镜头 |
| 31 至 37 | 中庭、书展、书库、自习室、咨询台、天窗和图书漂流区 |

静态工程共有 41 台相机。41 号相机保留独立分镜轨道，网站短片另行剪辑。若要编辑树木、人车或书架，请保留「90」组的实例原型。

## 还原范围与资料

本项目为独立三维可视化作品，未经学校审定。建筑轮廓与位置参考公开校图、校方图集、建设公告和开放地图。部分楼高、立面、地坪、植物和室内陈设含推估。智慧中心和 5 号研究生宿舍参考规划资料，实际情况以校园现状为准。天气及建造过程均为模拟，模型不适用于测绘或施工。

- [校方校园图集](https://www.glut.edu.cn/info/1148/21279.htm) · [馆舍风貌](https://lib.glut.edu.cn/info/1039/1050.htm) · [图书馆工程公告](https://www.glut.edu.cn/info/1073/39073.htm)
- 平面数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[衍生地理数据](data/site.json) 依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。坐标以米计，X 向东、Y 向北、Z 向上。
- 区域地形参考 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)，天空环境来自 [Poly Haven](https://polyhaven.com/license)（CC0）。
- 校名、题字和校徽相关标识归学校所有。[完整参考资料、音源及署名](docs/credits.txt)。

