# 代码英语词汇表（ENGLISH_CODE_VOCABULARY）

> **提取范围**：本项目自有代码（不含 `.venv` 第三方库）中真实出现的英文形式——
> 变量名、函数/方法名、类名、参数名、类型注解、文件名，以及代码注释中以英文出现的术语（如 SOI、mixin、HUD）。
> **提取规则**：驼峰/下划线命名拆分为独立单词；缩写给出完整英文名称；基础单词（get、set、name、status、count 等）不收录；
> 同一单词在不同语境含义不同时分别解释；无法从代码确认的缩写含义标记"待确认"。

---

## 一、数学与统计

| 英文单词/缩写      | 英文全称                        | 中文含义                  | 在当前项目中的具体含义                                     | 来源命名                                               |
| ------------ | --------------------------- | --------------------- | ----------------------------------------------- | -------------------------------------------------- |
| eps          | epsilon（ε）                  | 容差、公差；判定"差多少以内算相等/收敛" | 云台判停阈值：角度 `eps_deg=0.1°`、变倍 `eps_raw=7` 个原生单位   | `eps_deg` / `eps_raw`（core/ptz/motion.py）          |
| deg          | degree                      | 度（角度单位）               | 所有角度量的单位后缀，如带符号角度位移                             | `delta_deg` / `min_delta_deg` / `tilt_signed_deg`  |
| raw          | raw value / raw reading     | 原始值、原生读数（未经换算的设备数值）   | 接口原生读数：1°=100 原生单位；变倍 Z 范围 0~16384，判定一律以 Z 增量为准 | `zoom_raw_max` / `delta_raw` / `eps_raw`           |
| delta        | Δ（difference）               | 差值、增量（after − before） | 两次采样的带符号差；角度差、Z 读数差、倍数差                         | `delta_deg` / `delta_raw` / `delta_factor`         |
| displacement | displacement                | 位移（位置变化量）             | 水平+俯仰综合角位移（欧氏范数），判停用                            | `displacement_deg`（core/ptz/kinematics.py）         |
| median       | median                      | 中位数（排序取中间值，抗极端值）      | 时间窗内多帧指标按中位数聚合；ROI 中位亮度                         | `LuminanceStats.median` / `aggregate()`            |
| mean         | arithmetic mean             | 均值（算术平均）              | 灰度均值等画质指标的计算方式                                  | `LuminanceStats.mean`                              |
| std          | standard deviation          | 标准差（衡量波动大小）           | 对比度 = ROI 灰度标准差                                 | `LuminanceStats.std`                               |
| var          | variance                    | 方差（标准差的平方）            | 锐度 = 拉普拉斯方差                                     | `.var()`（image_quality.py）                         |
| percentile   | percentile                  | 百分位数                  | `p05`/`p95` 即 5%、95% 分位值（抗死黑/过曝）                | `np.percentile(gray, (5, 50, 95))`                 |
| hypot        | hypotenuse                  | 斜边；欧氏范数 √(x²+y²)      | 合成 pan+tilt 两轴位移为一个总位移                          | `math.hypot`（kinematics.displacement_deg）          |
| sign         | sign                        | 符号（正/负）               | 方向键期望符号：+1 增大/放大、−1 减小/缩小                       | `expected_sign`（core/ptz/compliance.py）            |
| signed       | signed                      | 带符号的（区分正负）            | 俯仰带符号角度：上仰为正、下俯为负                               | `tilt_signed_deg` / `_signed_wrap`                 |
| wrap         | wrap-around                 | 环绕、回绕（越界后从另一头继续）      | pan/tilt 各为 360° 圆，跨 0/360 边界按最短路径折算，避免假位移      | `pan_wrap_deg` / `tilt_wrap_deg` / `_signed_wrap`  |
| clamp        | clamp                       | 钳制（把值强行限制在区间内）        | 越界的变倍读数按端点钳制后再换算                                | `test_out_of_range_clamped` / zoom_factor 说明       |
| ratio        | ratio                       | 比率                    | 变倍前后倍率比 after/before（>1 放大、<1 缩小）               | `ZoomCheckResult.ratio`                            |
| linear       | linear                      | 线性（成正比）               | Z 与实际倍数为线性换算（8192 中点 → 13x）                     | `test_linear_midpoint`                             |
| midpoint     | midpoint                    | 中点                    | 16384 的一半 8192 对应 13x，验证线性                      | `test_linear_midpoint`                             |
| endpoint     | endpoint                    | 端点（区间的两端）             | 变倍两端 0/16384；距端点剩余量用于守卫                         | `test_endpoints` / `zoom_headroom_raw`             |
| headroom     | headroom                    | 余量（"头顶空间"，还能增长多少）     | 距变倍端点的剩余 Z 增量，端点守卫按此判定                          | `zoom_headroom_raw`（kinematics.py）                 |
| room         | room                        | 余量、剩余空间（此处非"房间"）      | 距上仰上限/下俯下限的剩余行程                                 | `_ensure_up_room` / `_ensure_down_room` 中变量 `room` |
| aggregate    | aggregate                   | 聚合（多个值合成一个代表值）        | 时间窗多帧指标逐字段取中位数聚合成一个                             | `aggregate()`（image_quality.py）                    |
| roundtrip    | round trip                  | 往返（去了再回来）             | 换算 → 逆换算 → 还原校验                                 | `test_inverse_roundtrip`                           |
| monotonic    | monotonic                   | 单调（只增不减）              | 单调时钟不受系统修改时间影响，用于超时计时                           | `time.monotonic()`（motion.py / consumers/stop_detector.py）    |
| inf          | infinity                    | 无穷大                   | 起始倍数 ≤0 时倍率比取无穷                                 | `math.inf`（compliance.py）                          |
| arctan2      | arctangent of two variables | 双参数反正切（按象限求角）         | 色相是环形量，用 sin/cos 均值反算角度                         | `np.arctan2`（image_quality.py）                     |
| deg2rad      | degree to radian            | 度 → 弧度                | 色相计算的角度单位转换                                     | `np.deg2rad`                                       |
| radians      | radian                      | 弧度（π rad = 180°）      | 色相环均值计算的角度单位                                    | `radians`（image_quality.py）                        |

## 二、图像处理与计算机视觉

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| ROI | Region of Interest | 感兴趣区域 | 归一化（0~1）统计区域，避开死黑/过曝/HUD 遮挡 | `Roi` / `cfg.roi`（core/vision/roi_metrics.py） |
| HSV | Hue, Saturation, Value | 色彩空间（色相/饱和度/明度） | 饱和度、色相计算的色彩空间 | `cv2.COLOR_BGR2HSV` |
| BGR | Blue, Green, Red | OpenCV 默认颜色通道顺序 | 帧统一为 BGR 后再计算指标 | `COLOR_BGR2GRAY` / `COLOR_BGR2HSV` |
| grayscale / gray | grayscale | 灰度（单通道黑白图） | 亮度/对比度/帧差的计算域 | `to_gray` / `COLOR_BGR2GRAY` |
| cvtColor | convert color | 颜色空间转换（cvt = convert 缩写） | BGR→灰度/HSV 的转换函数 | `cv2.cvtColor` |
| CV_32F | 32-bit float（OpenCV 深度常量） | 32 位浮点图像类型 | 拉普拉斯算子的输出深度 | `cv2.CV_32F`（image_quality.py） |
| luminance | luminance | 亮度（光度学术语） | ROI 灰度稳健统计（均值/中位/分位/标准差） | `LuminanceStats` / `luminance_stats()` |
| brightness | brightness | 亮度（0~255 感官指标） | 画质指标之一；光圈调节验证的主指标 | `ImageMetrics.brightness` |
| contrast | contrast | 对比度（明暗展开程度） | 灰度标准差衡量 | `ImageMetrics.contrast` |
| saturation | saturation | 饱和度（色彩鲜艳程度） | HSV 的 S 通道均值 | `ImageMetrics.saturation` |
| hue | hue | 色相（色彩种类，环形量不能直接平均） | S 加权的色相环均值 | `ImageMetrics.hue_deg` |
| sharpness | sharpness | 锐度（画面清晰程度） | 拉普拉斯方差衡量 | `ImageMetrics.sharpness` |
| colorfulness | colorfulness | 色彩丰富度 | Hasler-Süsstrunk 算法指标 | `ImageMetrics.colorfulness` |
| Laplacian | Laplacian operator | 拉普拉斯算子（二阶导数，对边缘敏感） | 锐度指标的计算方法 | `cv2.Laplacian` |
| Gaussian blur | Gaussian blur | 高斯模糊 | USM 锐化中的模糊步骤 | `cv2.GaussianBlur`（script/image_quality_demo.py） |
| USM | Unsharp Masking | 反锐化掩模（经典锐化算法） | 合成变形模拟"调大锐度" | `_sharpness_up` 注释（image_quality_demo.py） |
| SOI | Start of Image | JPEG 起始标记（FFD8） | MJPEG 管道按 SOI 找帧头 | `_SOI`（media/rtsp_source.py） |
| EOI | End of Image | JPEG 结束标记（FFD9） | MJPEG 管道按 EOI 找帧尾 | `_EOI`（media/rtsp_source.py） |
| SOF | Start of Frame | JPEG 帧头段（含宽高信息） | 不用第三方库直接读 JPEG 宽高 | `jpeg_size()`（rtsp_snapshot_demo.py） |
| frame | frame | 帧（一幅画面） | 采帧、时间窗统计的基本单位 | `Frame` / `FrameSample`（media、core/vision） |
| fps | frames per second | 帧率 | RTSP 重采样输出帧率（默认 4） | `RtspFrameSource(fps=4.0)` |
| decode | decode | 解码（字节 → 图像） | JPEG 字节流解码为 BGR 图像 | `cv2.imdecode` |
| encode | encode | 编码（①字符 → 字节 ②图像编码） | ①`encoding="utf-8-sig"` 字符编码 ②MJPEG 输出即 JPEG 编码 | `encoding=` 参数 / `-vcodec mjpeg` |
| imdecode / imwrite | image decode / image write | 图像解码 / 图像写盘（im = image 前缀） | 帧解码与证据帧存盘 | `cv2.imdecode` / `cv2.imwrite` |
| snapshot | snapshot | 快照（抓取的一帧/一次即时状态） | RTSP 单帧截图 demo；构造时读一次 config 的"快照" | rtsp_snapshot_demo.py / ptz_poll.py 注释 |
| capture | capture | 采集、抓取 | 帧源取一帧；时间戳必须在 capture() 内现场采集 | `capture()`（media/base.py） |
| annotate | annotate | 标注 | 保存带 ROI 绿框标注的图像证据 | `save_roi_annotated`（evidence.py） |
| crop | crop | 裁剪 | 切出 ROI 子图再统计 | `crop()`（roi_metrics.py） |
| mask | mask | ①图像处理：掩膜（限制操作区域）②日志脱敏：打码 | 本项目 `_mask_secrets` 是打码义（pwd 不进日志）；掩膜为 CV 通用义 | `_mask_secrets`（client/base_client.py） |
| baseline | baseline | 基线（对比的参照） | 动作前 2 秒的基线窗口 | `TimeWindow("baseline", ...)`（frame_window.py） |
| steady | steady state | 稳态（变化平息后的状态） | 动作后 2 秒的稳定窗口 | `TimeWindow("steady", ...)` / `steady_window_ms` |
| transition | transition | 过渡（变化进行中） | 动作起止之间的过渡窗口 | `TimeWindow("transition", ...)` |
| freeze | freeze | 冻结（画面停滞不更新） | 稳态窗相邻帧差持续过低判定画面冻结 | `FreezeDetectionAnalyzer` |
| frame diff | frame difference | 帧差（相邻两帧的差异） | 冻结检测/过渡检测的基础度量 | `frame_diff()`（roi_metrics.py） |
| trend | trend | 趋势（变化方向） | 亮度变化的方向结论：变亮/变暗 | `details={"trend": ...}`（brightness_change.py） |

## 三、网络与流媒体

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| HTTP | HyperText Transfer Protocol | 超文本传输协议 | 设备接口层走 http | `cfg.device_api.base_url` |
| HTTPS | HTTP Secure（HTTP over TLS/SSL） | 安全版 HTTP | Web 站点为 https，自签名证书需忽略校验 | `cfg.site.url` / `ignore_https_errors` |
| SSL | Secure Sockets Layer | 安全套接层（TLS 的前身） | ssl 模块构建不校验证书的上下文 | `ssl._create_unverified_context` / `verify_ssl` |
| API | Application Programming Interface | 应用程序接口 | 设备接口配置段（CGI 接口客户端） | `cfg.device_api` |
| CGI | Common Gateway Interface | 通用网关接口（Web 服务器调用程序的标准） | 球机接口 `/cgi-bin/ptz_abs_cgi` | `POSITION_PATH`（ptz_client.py） |
| URL | Uniform Resource Locator | 统一资源定位符 | 站点/接口地址 | `BASE_URL` / `base_url` |
| RTSP | Real Time Streaming Protocol | 实时流协议 | 摄像头拉流地址 rtsp://…:554/12 | `RtspFrameSource` |
| TCP | Transmission Control Protocol | 传输控制协议（可靠、有序） | RTSP 强制走 TCP，避免丢包 | `-rtsp_transport tcp` |
| UDP | User Datagram Protocol | 用户数据报协议（快、可能丢包） | 注释"走 TCP 避免 UDP 丢包" | rtsp_source.py 注释 |
| MJPEG | Motion JPEG | 逐帧 JPEG 编码的视频流 | ffmpeg 输出格式，管道按 JPEG 边界切帧 | `-f image2pipe -vcodec mjpeg` |
| lavfi | libavfilter | ffmpeg 的虚拟滤镜输入源 | 离线自检用内置测试信号（不连网络） | `input_format="lavfi"`（rtsp_snapshot_demo.py） |
| stream | stream | ①音视频流/码流 ②字节流（stdout） | ①主/子码流切换 ②ffmpeg 输出的管道字节流 | `MAIN_STREAM_SEL` / `stdout=subprocess.PIPE` |
| pipe / pipeline | pipe | 管道（进程间字节流通道） | ffmpeg 把 JPEG 写到 stdout 管道 | `subprocess.PIPE` / `-f image2pipe` |
| socket | socket | 套接字（网络通信端点） | ffmpeg 的 socket 读写超时（`-stimeout`，微秒） | `-stimeout`（rtsp_snapshot_demo.py） |
| auth | authentication | 鉴权（验证身份） | user/pwd 拼在 URL 上做唯一鉴权 | `cfg.device_api.auth` / `default_params` |
| transport | transport | 传输（层） | 接口/网络异常统一包装为传输异常 | `TransportError`（base_client.py） |
| retry | retry | 重试（失败后再发） | 重试含首次共 retries+1 次 | `retries`（base_client.py） |
| timeout | timeout | 超时（最长等待时间） | 接口超时 5s；判停轮询超时 15s | `timeout_ms` / `poll_timeout_ms` |
| header | header | 报文头（请求头字段） | 请求头 Content-Type 等 | `headers`（base_client.py） |
| payload | payload | 载荷（实际承载的数据） | HTTP 响应体字节 | `payload = resp.read()` |
| ctx / context | context | 上下文（环境配置对象） | ①SSL 上下文 `ctx` ②浏览器上下文（独立会话）`browser.new_context()` | `ctx`（base_client.py）/ `new_context` |
| fallback | fallback | 兜底、回退（主选不可用时启用） | ffmpeg 的备选安装路径；networkidle 超时的兜底等待 | `FFMPEG_FALLBACKS` / `WAIT_FALLBACK_MS` |
| hostname | hostname | 主机名（URL 中的主机部分） | 校验 Web UI 与接口是否指向同一台设备 | `urlparse(...).hostname` |
| urlencode | URL encode | URL 编码（参数转成合法格式） | 拼接查询参数（含鉴权） | `urllib.parse.urlencode` |
| urlparse | URL parse | URL 解析（拆出各组成部分） | 拆 scheme/netloc/path/query | `urllib.parse.urlparse` |
| scheme | scheme | 方案（URL 的协议部分） | 同源比较中的 http/https | `u.scheme`（crawl_site.py） |
| netloc | network location | 网络位置（主机:端口部分） | 站点同源判断 | `u.netloc`（crawl_site.py） |
| origin | origin | 源（协议+主机+端口，Web 安全概念） | 整站抓取只抓同源链接 | `is_same_site(url, origin)` |
| query | query | ①查询（函数）：注入的采样函数 ②查询串：URL 问号后的参数 | ①`self.query` 传 `get_position` ②`parts.query` 拼 URL 指纹 | `query`（core/polling/poller.py）/ `parts.query` |
| RTC | Real-Time Communication | 实时通信（WebRTC） | 预览页视频播放器元素 ID | `#rtc_media_player`（preview_page.py） |
| UA / user agent | User Agent | 用户代理（浏览器标识字符串） | 整站抓取伪装成 Chrome 浏览器 | `user_agent=`（crawl_site.py） |

## 四、Python 编程与并发

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| dataclass | dataclass | 数据类（自动生成构造等样板方法） | 位置/指标等纯数据模型的声明方式 | `@dataclass` |
| frozen | frozen | 冻结（实例不可变） | 位置与换算关系创建后不可被意外修改 | `@dataclass(frozen=True)` |
| asdict | as dictionary | dataclass 实例转字典 | 证据 JSON 序列化 | `asdict(before)`（ptz_api_case.py） |
| mixin | mixin | 混入类（一组方法注入多个类复用） | 原子操作只写一份，页面/组件共用 | `PageActions` mixin（browser/） |
| protocol | protocol（typing.Protocol） | 协议（结构化鸭子类型接口） | 实现 Analyzer 协议即可接入视觉断言层 | `class Analyzer(Protocol)`（analyzers/base.py） |
| ABC | Abstract Base Class | 抽象基类 | 帧源的抽象基类 | `FrameSource(ABC)`（media/base.py） |
| abstractmethod | abstract method | 抽象方法（子类必须实现） | start/stop/capture 三件套 | `@abstractmethod` |
| contextmanager | context manager | 上下文管理器（with 语句支持） | 动作打标自动记录起止时间戳 | `@contextmanager` / `action_mark()` |
| wraps | functools.wraps | 装饰器辅助：让包装函数保留原函数名等元信息 | 方法日志埋点装饰器 | `@functools.wraps(func)`（page_actions.py） |
| callable | callable | 可调用对象（能加 () 调用的东西） | 注入的采样函数的类型注解 | `Callable[[], PtzPosition]` |
| Literal | literal type | 字面量类型（只允许列出的值） | 窗口类型限定为三种 | `Literal["baseline", "transition", "steady"]` |
| Iterable / Sequence / Mapping | iterable / sequence / mapping | 可迭代对象 / 序列 / 映射 | 类型注解三件套 | `Iterable[FrameSample]` 等（frame_window.py） |
| default_factory | default factory | 默认值工厂（惰性生成默认值） | dataclass 字段默认空字典 | `field(default_factory=dict)` |
| factory | factory（pattern） | 工厂（模式）：按名/按配置创建对象 | 按 config 构建换算关系 | `_kinematics_from_config()`（consumers/stop_detector.py） |
| kwargs | keyword arguments | 关键字参数包 | 通用参数透传 | `**kwargs` |
| argv | argument vector | 命令行参数列表 | CLI 参数被当作配置覆盖项读取 | `sys.argv` / `from_cli()` |
| CLI | Command-Line Interface | 命令行界面 | 命令行覆盖配置（如 login.password=xxx） | `OmegaConf.from_cli()`（config/） |
| repr | representation | 对象的调试字符串表示 | 错误消息用 `!r` 带响应原文 | `f"{text!r}"` |
| alias | alias | 别名（同一事物的另一个名字） | 接口字段别名：XCoord/P ↔ pan | `_FIELD_ALIASES`（ptz_client.py） |
| RE | Regular Expression | 正则表达式 | 命名后缀 `_RE` | `_SECRET_RE` / `_PAIR_RE` |
| daemon | daemon（thread） | 守护线程（随主进程自动退出） | ffmpeg 的 stdout/stderr 读取线程 | `threading.Thread(daemon=True)` |
| thread | thread | 线程（并发执行单元） | 常驻拉流的读取线程 | `threading.Thread`（rtsp_source.py） |
| queue | queue | 队列（先进先出） | 最新帧队列；nowait 版本不等待直接抛异常 | `queue.Queue` / `get_nowait` |
| event | event | 事件标志（线程间发信号） | 首帧就绪标志、停止信号 | `threading.Event`（rtsp_source.py） |
| Popen | process open | 启动子进程 | 常驻 ffmpeg 进程 | `subprocess.Popen` |
| terminate / kill | terminate / kill | 终止进程（温和）/ 强杀进程 | 停 ffmpeg 先 terminate 再 kill 兜底 | `proc.terminate()` / `proc.kill()` |
| join | join | 等待线程/进程结束 | 回收 ffmpeg 读取线程 | `thread.join(timeout=2)` |
| buffer | buffer | 缓冲区（临时字节容器） | 帧字节累积缓冲；`bufsize=0` 关闭缓冲 | `bufsize` / `bytearray` |
| chunk | chunk | 数据块（每次读的一段） | 每次从管道读 8192 字节 | `proc.stdout.read(8192)` |
| stdout / stderr | standard output / standard error | 标准输出流 / 标准错误流 | ffmpeg 的两个输出管道 | `stdout=subprocess.PIPE` |
| poll / polling | poll | 轮询（周期性反复查询） | 动态采样循环：按需求等级节奏采样、判定在后端消费 | `Poller` / `SamplingLevel` |
| interval | interval | 间隔（周期） | 采样等级周期（毫秒） | `interval_ms`（core/polling/sampling_level.py） |
| deadline | deadline | 截止时刻（超时的边界） | `deadline = time.monotonic() + timeout` | consumers/stop_detector.py |
| async / await | asynchronous | 异步（先让出等结果）/ 等待异步结果 | 采样循环的异步形态 | `async def run()` / `await` |
| sync | synchronous | 同步（等结果再继续） | Playwright 同步客户端（区别于 async_api） | `playwright.sync_api` |
| to_thread | to thread | 把同步函数放到线程池执行 | 阻塞的 urllib 查询不卡事件循环 | `asyncio.to_thread(self.query)` |
| loop | (event) loop | 事件循环（asyncio 的调度核心） | `loop.time()` 计算超时时间 | `asyncio.get_running_loop()` |
| uint8 | unsigned 8-bit integer | 无符号 8 位整数（0~255） | 图像像素的数据类型 | `np.uint8` |

## 五、自动化测试（Playwright / pytest / unittest / Allure）

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| selector | selector | 选择器（定位元素的规则字符串） | 页面对象中的 `*_SEL` 定位常量 | `USERNAME_SEL` / `#userName` |
| locator | locator | 定位器（Playwright 的元素代理对象） | `.locator(sel).first` 获取元素 | `page.locator()` |
| DOM | Document Object Model | 文档对象模型（页面的对象树） | domcontentloaded：DOM 加载完成即返回 | `wait_until="domcontentloaded"` |
| networkidle | network idle | 网络空闲（一段时间无请求） | 页面就绪判据（超时有兜底等待） | `wait_for_load_state("networkidle")` |
| UI | User Interface | 用户界面 | 用例分层中的 UI 触发（浏览器操作） | ptz_api_case.py 注释"UI 触发" |
| assertion | assertion | 断言（条件不成立即失败） | 断言层组合 core 结果与阈值，抛 AssertionError | `assert_ptz_moved` / `assertions/` |
| evidence | evidence | 证据（失败现场留存） | 截图 + JSON 归档到 reports/ | `EvidenceStore`（core/vision/evidence.py） |
| mock | mock | 模拟替身（测试中替换真实依赖） | 不连设备测试接口解析 | `unittest.mock`（tests/） |
| patch | patch | 打补丁（临时替换对象） | mock 传输层返回假响应 | `patch.object(PtzClient, "get_text")` |
| assertAlmostEqual | assert almost equal | 断言近似相等（带容差的浮点比较） | 角度/倍数换算的回归测试 | `assertAlmostEqual`（tests/） |
| hold | press and hold | 长按（按住不放） | 方向键/变倍长按指定毫秒 | `press_and_hold` / `move_and_hold` |
| bounding box | bounding box | 包围盒（元素的矩形位置与尺寸） | 取按钮中心坐标再按住 | `bounding_box()` |
| hover | hover | 悬停（鼠标停在元素上） | 原子操作封装 | `page.hover(selector)` |
| wheel | mouse wheel | 鼠标滚轮 | 滚动操作 | `mouse_wheel(dx, dy)` |
| dblclick | double click | 双击 | 原子操作封装 | `dblclick()`（page_actions.py） |
| sequential | sequential | 顺序逐个（地） | `press_sequentially` 逐字输入 | `locator.press_sequentially` |
| steps | steps | 步进数（分几步移动，模拟平滑轨迹） | `mouse.move(..., steps=5)` 拖动滑块更真实 | `steps=5` / `steps=10` |
| role | role | （可访问性）角色 | 语义化定位导航链接 | `get_by_role("link", name="预览")` |
| channel | channel | 渠道（指定浏览器发行版） | 用系统安装的 Chrome 而非内置 Chromium | `channel="chrome"` |
| headless | headless | 无头（不显示浏览器窗口） | 配置可切换有无头 | `headless=cfg.site.headless` |
| headed | headed | 有头（显示浏览器窗口） | Allure 环境信息中与 headless 相对 | `chrome('headless' if ... else 'headed')` |
| fixture | fixture | 夹具（测试前准备/测试后清理的共享资源） | 接口客户端 + 浏览器会话 session 级复用 | `@pytest.fixture`（tests/e2e/conftest.py） |
| scope | scope | 作用域（fixture 的共享范围） | session 级整个测试会话只初始化一次 | `scope="session"` |
| session | session | 会话（一次完整测试运行） | 物理设备有状态，会话内共享同一登录 | `pytest_sessionfinish` / `scope="session"` |
| conftest | configuration for tests | pytest 约定的配置文件（放 fixture 和钩子） | 设备/浏览器 fixture 所在文件 | `tests/e2e/conftest.py` |
| yield | yield | 让出/产出（此处分隔 fixture 的准备与清理） | `yield view` 之前为准备、之后为清理 | conftest.py `yield view` |
| parametrize | parametrize | 参数化（同一用例展开多组参数） | 方向/变倍用例按方向名展开 | `@pytest.mark.parametrize` |
| mark | mark | 标记（给用例打分类/过滤标签） | e2e 标记便于选择执行 | `pytestmark = pytest.mark.e2e` |
| E2E / e2e | end-to-end | 端到端（真实环境全链路） | tests/e2e：真设备 + 真浏览器全链路判定 | `tests/e2e/` 目录 / `pytest.mark.e2e` |
| xdist | distributed（pytest-xdist 插件） | 分布式并行执行测试 | 云台有状态，禁止 `-n` 并行（会打乱序列） | test_ptz_api.py 注释 |
| feature / story | feature / story | 特性 / 故事（Allure 报告的两级分组） | "云台接口判定"/"方向转动" | `@allure.feature` / `@allure.story` |
| severity | severity | 严重级别（Allure 优先级标记） | CRITICAL（关键级） | `allure.severity_level.CRITICAL` |
| step | step | 步骤（Allure 报告里的操作分段） | 用 allure.step 包裹完整判定链路 | `with allure.step(...)` |
| verdict | verdict | 判定结论（人话结论） | 冻结检测输出的"画面更新/疑似冻结" | `details={"verdict": ...}`（freeze_detection.py） |
| PoC | Proof of Concept | 概念验证（最小可行演示） | 页面截图帧源是视频流接入前的过渡方案 | screenshot_source.py 注释 |

## 六、相机与云台业务领域

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| PTZ | Pan-Tilt-Zoom | 云台（水平-俯仰-变倍一体机） | 球机；接口、换算、断言全套围绕它 | `PtzClient` / `core/ptz` / `ptz_abs_cgi` |
| abs | absolute | 绝对（位置） | CGI 接口名 ptz_abs_cgi = 绝对位置云台接口 | `ptz_abs_cgi`（ptz_client.py） |
| pan | pan | 水平旋转（左右转） | XCoord/P 字段对应的轴，0~36000（0~360° 环绕） | `pos.pan` |
| tilt | tilt | 俯仰（上下转） | YCoord/T 字段；360° 垂直圆模型（0°=水平、上仰为正） | `pos.tilt` |
| zoom | zoom | 变倍（改变焦距倍数，区别于聚焦） | CZoom/Z 字段；0~16384 ↔ 1~25x 线性 | `pos.zoom` / `hold_zoom` |
| focus | focus | 聚焦（调整成像清晰度） | 近焦/远焦调节 | `focus()`（ptz_panel.py） |
| iris | iris | 光圈（控制进光量） | 光圈增大/减小（对应画面亮度变化验证） | `iris()` / `PTZ_IRIS_ADD_SEL` |
| preset | preset | 预置位（保存的命名位置点） | 设置/调用预置点 1~3 | `preset_set` / `preset_call` |
| prepoint | preset point | 预置点（输入控件） | 预置点编号的输入框 | `PREPOINT_SEL`（#prepoint） |
| kinematics | kinematics | 运动学（坐标与运动的数学） | 原生读数 ↔ 角度/倍数换算、环绕感知位移 | `PtzKinematics`（core/ptz/） |
| compliance | compliance | 合规、符合度（是否满足规格） | 方向+幅度达标判定，返回结构化结果不抛异常 | `compliance.py` / `check_motion` |
| converged | converged | 收敛（波动逐渐减小到停） | 判停条件：连续 count 次相邻采样收敛 | `is_converged` / `StopDetector.assert_stopped` |
| main / sub stream | main / sub stream | 主码流/子码流（高清/流畅两档） | 视频工具栏切换码流 | `MAIN_STREAM_SEL` / `SUB_STREAM_SEL` |
| elec zoom | electronic zoom | 电子放大（数字变焦） | 局部放大功能按钮 | `ELECZOOM_SEL`（#web_eleczoom） |
| talk / voice | voice talk / intercom | 语音对讲；voice 另指声音开关 | 扩展面板对讲；工具栏声音开关（两处含义不同） | `TALK_SEL` / `VOICE_SEL`（两组件各一） |
| exposure | exposure | 曝光（感光量） | 区域曝光功能；自动曝光会吃掉亮度变化 | `zone_exposure` / `ICON_ZONE_EXPOSURE_SEL` |
| auto scan | auto scan | 自动扫描（云台自动巡航） | 扩展功能按钮 | `AUTO_SCAN_SEL` |
| playback | playback | 回放（录像播放） | 录像回放视图的页面对象 | `PlaybackPage` / `#playbackbtn` |
| record | record | 录像 | 手动录像按钮 | `RECORD_SEL`（#web_record） |
| snap | snap（snapshot） | 抓图（单帧截图） | 播放器抓图按钮 | `SNAP_SEL`（#web_snap） |
| fullscreen | full screen | 全屏 | 全屏切换按钮 | `FULLSCREEN_SEL` |
| 3D positioning | 3D positioning | 3D 定位（画面框选让云台转过去） | 扩展功能 3D 定位 | `use_3d` / `ICON_3D_SEL` |
| XCoord / YCoord | X / Y coordinate | X / Y 坐标 | set 接口的水平/俯仰参数名（原生读数取整） | `set_position` 参数（ptz_client.py） |
| CZoom | C Zoom（**待确认**：C 的具体指代无法从代码确认） | 变倍读数字段 | get/set 接口的变倍参数 | `CZoom`（ptz_client.py） |
| slider | slider | 滑块 | 云台速度滑块组件 | `SpeedSlider`（browser/preview/） |
| handle | handle | 手柄、把手 | 滑块的可拖动圆钮 | `SLIDER_HANDLE_SEL` |
| drag | drag | 拖动（按住移动） | 速度面板来回拖动调速 | `speed.drag_panel` / `speed_panel(rounds=)` |
| HUD | Heads-Up Display | 抬头显示（画面上悬浮的控件层） | ROI 要避开的页面 HUD 遮挡区 | config.yaml roi 注释 |
| add / sub | add / subtract | 加 / 减（按钮方向） | zoomAdd=放大、zoomSub=缩小；注意 `SUB_STREAM` 中 sub = secondary（子）义 | `PTZ_ZOOM_ADD_SEL` / `PTZ_ZOOM_SUB_SEL` |

## 七、字符编码、日志与脚本杂项

| 英文单词/缩写 | 英文全称 | 中文含义 | 在当前项目中的具体含义 | 来源命名 |
|---|---|---|---|---|
| UTF-8 | 8-bit Unicode Transformation Format | 8 位 Unicode 转换格式（字符编码） | 全项目默认编码 | `encoding="utf-8"` |
| BOM | Byte Order Mark | 字节序标记 | utf-8-sig = 带 BOM 的 UTF-8（Windows 记事本兼容） | `encoding="utf-8-sig"`（logger.py） |
| GBK | GuoBiao Kuozhan（国标扩展，汉字内码扩展规范） | 中文编码标准 | Windows 控制台默认 GBK，需改 UTF-8 防乱码 | rtsp_snapshot_demo.py 注释 |
| ASCII | American Standard Code for Information Interchange | 美国信息交换标准代码（基础英文字符集） | Allure 环境信息只写 ASCII 防乱码 | conftest.py 注释 |
| rotation | rotation（日志轮转） | 轮转（日志按条件滚动生成新文件） | 日志 10 MB 轮转 | `cfg.log.rotation` |
| retention | retention | 保留（旧文件保留时长） | 日志保留 7 天 | `cfg.log.retention` |
| reconfigure | reconfigure | 重新配置（运行时改设置） | 输出流改 UTF-8 编码 | `stream.reconfigure(encoding="utf-8")` |
| MD5 | Message-Digest Algorithm 5 | 摘要算法（任意数据 → 固定长度指纹） | URL 查询串生成文件名指纹 | `hashlib.md5`（crawl_site.py） |
| hexdigest | hexadecimal digest | 十六进制摘要 | 取摘要前 8 位拼进文件名 | `.hexdigest()[:8]` |
| BFS | Breadth-First Search | 广度优先搜索（一层层向外遍历） | 整站链接遍历（含 depth 深度控制） | crawl_site.py 注释 |
| SPA | Single-Page Application | 单页应用（不整页刷新切换视图） | 预览/回放/设置三个 SPA 视图单独存档 | `SPA_VIEWS`（crawl_site.py） |
| normalize | normalize | 归一化、规整化（统一成标准形式） | URL 去锚点、去末尾斜杠 | `normalize_url` |
| suffix | suffix | 后缀（文件扩展名） | 按 .jpg/.css 等跳过非页面资源 | `Path(u.path).suffix` |
| stem | stem | 主干（文件名去掉扩展名的部分） | 重名文件加序号时保留主名 | `Path(base).stem` |
| href | hypertext reference | 超文本引用（a 标签的链接地址属性） | 收集站内所有 `a[href]` 链接 | `eval_on_selector_all("a[href]", ...)` |
| ext | extension | 扩展名 | 跳过的扩展名集合 | `SKIP_EXT` |
| eval | evaluate | 求值、执行（表达式） | 在所有匹配元素上执行 JS 取 href | `eval_on_selector_all`（crawl_site.py） |
| JSON | JavaScript Object Notation | 数据交换格式 | 请求体与证据文件 | `json.dumps` / `application/json` |
| HTML | HyperText Markup Language | 超文本标记语言 | 页面内容存档 | `save_html` / `page.content()` |
| PNG | Portable Network Graphics | 便携式网络图形（无损图片格式） | 截图证据格式 | `.png`（base_page.py） |
| JPEG | Joint Photographic Experts Group | 联合图像专家组（有损图片格式） | RTSP 流帧的编码格式 | `_SOI` / `-vcodec mjpeg` 注释 |

---

## 附注

1. **待确认项**：`CZoom` 中前缀 `C` 的具体指代（Camera / Current 等）在项目代码与注释中均无说明，标记待确认。
2. **专有名词**（无英文全称展开）：Playwright（浏览器自动化框架）、Allure（测试报告框架）、OmegaConf（配置库）、loguru（日志库）、pytest（测试框架）、ffmpeg（音视频工具）、OpenCV/cv2（视觉库）、matplotlib（绘图库）、Qt（GUI 框架，仅出现在 pyproject.toml 依赖声明中，代码未使用）。
3. **一词多义已分别解释**：`mask`（CV 掩膜 / 日志打码）、`stream`（码流 / 字节流）、`query`（查询函数 / URL 查询串）、`sub`（subtract 减方向 / secondary 子码流）、`ctx / context`（SSL 上下文 / 浏览器上下文）、`voice`（对讲 / 声音开关）、`encode`（字符编码 / 图像编码）、`room`（余量，非"房间"）、`headroom`（剩余行程，非"头上空间"字面义）。
4. 以下概念在代码注释中**仅以中文出现**，对应的英文术语值得一并记忆：幂等（idempotent，set_position 的绝对位置指令）、线性退避（linear backoff，重试间隔）、直方图（histogram，对比度解释）、降采样（downsample，fps 重采样）、端到端（end-to-end，见 `E2E` 条目）、预置位守卫（guard，限位让行程）。

## 统计

| 分类 | 词条数 |
|---|---|
| 一、数学与统计 | 28 |
| 二、图像处理与计算机视觉 | 35 |
| 三、网络与流媒体 | 31 |
| 四、Python 编程与并发 | 38 |
| 五、自动化测试 | 35 |
| 六、相机与云台业务领域 | 29 |
| 七、字符编码、日志与脚本杂项 | 21 |
| **总计** | **217** |
