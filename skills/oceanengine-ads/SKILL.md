---
name: oceanengine-ads
description: 通过已授权的巨量引擎管理网关操作小游戏广告，支持创建与批建、账户切换、预算出价排期调整、启停删除、抖音评论管理、报表分析及只读监控。适用于已有兼容网关的投放协作，账户和凭证由使用者本地配置。
---

# 巨量引擎游戏投放

通过本技能的脚本复用已验证的管理流程。网关负责OAuth、Token刷新、账户/游戏归属与平台接口；客户端负责明确选择账户、计划、幂等恢复及回读。服务器必须兼容管理网关v8协议，账户须具备平台授权及网关登记。

## 接入与范围

- 首次接入或换电脑时读[接入说明](references/onboarding.md)，运行`scripts/setup.py doctor`。没有配置时先完成本地配置；不能继承仓库作者的账户、服务器或权限。
- 添加账户时读同一接入说明的“自助添加账户”：`setup.py accounts`查看可接入账户，用户明确指定后用`setup.py add-account 别名=账户ID --run-id 唯一标识`。可用`--profile 档案ID --game-app-id 游戏ID`绑定独立授权和服务器已配置的游戏。需要有效网关密钥、operator配置及服务端`discover_accounts/register_account`能力；登记不授予新的平台OAuth权限，不注册任意游戏模板或启投。中断复用原run-id，回读成功后才保存本地别名。
- 其他授权身份接入时读接入说明的“新身份的隔离授权”，用`setup.py authorize-profile 档案ID --run-id 唯一标识`生成新链接，授权后用`authorization-status`查询，再对明确账户执行带`--profile`的登记。授权确认本身不会自动扩大管理范围；不能用旧全局回调覆盖已有账户凭证。
- 路径使用本技能绝对路径；运行目录使用用户当前业务工作区。默认状态保存在工作区`.oceanengine-ads/`，不会写入技能安装目录。可用`OCEANENGINE_ADS_HOME`指定独立状态目录。
- 每次先确定账户别名或ID，然后读取实时库存定位项目和广告。多个账户出现相同V02等名字时，先选账户；重名或多广告不能靠猜测定位。
- 已有参数明确且用户已授权的投放操作直接执行，不重复询问许可。金额、对象或影响范围确实不明确时先澄清缺失值。建议值、示例命令和本地operator模式均不等于用户下达了投放指令。
- 使用者的本地配置默认只读。operator须由管理员在本机配置并由服务端授予所需权限；本地模式只是误操作保护，不是服务端用户权限隔离。

默认`setup.py accounts`只代表默认OAuth身份的发现结果，不代表整个网关账户全集。独立身份用`accounts --profile 档案`，以目标行的game_app_id和managed状态核对；已登记账户可直接按本地别名运行doctor/status，不能因默认发现缺失就要求重授权或改服务器。完整交接顺序见接入说明“同事接入与故障定位顺序”。

创建巨量标准广告时，`new-ad` / `new-campaign` 可用 `--cta 立即玩`，多个按钮重复该参数。批量清单每行用 `"call_to_action_buttons":["立即玩"]`。每条广告可指定 1–10 个按钮，每个 2–6 字；省略时沿用游戏模板。创建仍为暂停状态，平台回读须匹配 CTA。

## 创建前核对与智擎素材启停

插件1.3.35与网关v11新增标准 `creation-preview`，可对新建或原 `creation_id` 的恢复做线上只读预检。遇到卖点、触点、素材可用性或旧版创建报错时，先读[创建预检与素材核验](references/creation-preflight.md)。7日/30日ROI还需对应事件已登记，可用 `ensure-game-events --roi-mode 7d|30d` 准备；事件登记不等于实际收入回传已验收。产品卖点为6–9字，ASCII字符按半字计；报错索引从0开始并包含模板版本。网关按授权档案和游戏实时核对已配置源项目，完整继承触点参数；未核验或跨游戏时不能套用默认触点。

智擎单条视频启停使用 `ubmax-pro-material-status PROJECT_ID --material-ids MID --status ENABLE|DISABLE`，明确账户及稳定run-id。该入口调专用项目素材接口；`material-status`仍只用于标准promotion。回读必须确认指定素材、同项目其余素材和项目开关，异常按原任务复核。

## 选择流程

按当前任务只读所需参考，不必加载所有文档：

- 查询账户、调整预算/ROI/时间、启停、修改或删除：读[操作命令](references/commands.md)，调用`scripts/ads.py`。
- 新建单条/项目配广告/批量创建：先准备目标账户可用的视频和封面 ID、单图 ID 或图集 ID。带 BGM 的图集按操作命令先上传音频，再创建图集。一个单元挂多条视频时，`new-ad` 和 `new-campaign` 用 `--videos-file`，批量清单每行可用 `videos`。新项目及广告默认暂停；向运行中项目新建广告保留父项目开关。具体游戏、授权抖音号、产品图和落地页来自目标网关配置。 需要 7 日变现 ROI 时，按操作命令使用 `--roi-mode 7d` 并核对网关能力。
- 查看今天/昨天/按小时的数据：运行`scripts/report_ads.py`，以用户所在时区确定自然日。先看消耗、曝光、点击、激活，再看对应变现口径。
- 周期监控：读[监控与分析](references/monitoring.md)。当前监控脚本严格只读，用户的“只提醒、不关停”必须保留，不得根据告警自行暂停广告。

所有写操作用独立`--run-id`，全局参数放在子命令前。预览用`--dry-run`，恢复用`resume <原run-id>`。通过`--account`明确本次业务账户；保存的回执绑定账户，不能在另一个账户重放。

## 输出与上下文

日常优先使用 `batch-create` 执行整批任务，轮询交给客户端脚本。默认输出已限制列表展开量，完整查询数据在 `details_file`，执行回执在 `receipt`。创建结果直接显示对象 ID 和核验状态，失败保留原 run-id 与 creation_id。先按摘要决定下一步，仅按需读取文件中的字段。上传预演不显示 Base64，即使用 `--full-output` 也只输出文件名和字节数。排查确需完整 JSON 时在子命令前加 `--full-output`。避免整份读取上传 plan.json / receipt.json，其中含供恢复使用的文件编码。技能入口与当前任务对应的参考文档按需读取。

## 执行与验收

1. 从实时库存确认目标存在、归属正确，以及当前开关/预算/出价。
2. 将用户指令转换成已有命令或JSON参数文件，保存可追踪的计划；复用现成入口，不为日常操作新写API脚本。
3. 等待原job结束并核对回读。`partial`、`mismatch`、`uncertain`或`interrupted`不能当作成功，也不能换新幂等键盲重试。
4. 超时先查原回执和job；重复调用`resume`会复用原job。平台明确拒绝某创建阶段且该阶段未产生新对象，修正原因后才使用原creation_id恢复；保留先前已成功创建的暂停项目。
5. 报告实际生效值、作用账户和广告、当前投放/审核状态。名称中的“暂停”或旧ROI文本不代表实际参数。API接受启用请求不等于已经获得曝光。

修改广告文案时区分`title_material_list`广告标题、`product_info.selling_points`产品卖点和`product_info.titles`产品名。广告文案通常指标题；不确定时先读取实际内容。`edit-ad`会保留完整可写素材段，避免只修改卖点时丢失必填标题、视频或落地页。

删除只在用户明确要求删除时调用。固定流程为暂停父项目和子广告、删除子广告、删除项目，再读取确认；保留目标不能进入删除清单。已删除的历史批次不会因为技能安装或恢复任务而重建。

## 分析纪律

- 查询失败或缺失指标不可当成0；零曝光时不能把默认CTR/CPC/CPA当有效表现。
- 不平均分小时ROI；优先使用平台汇总，注意金额显示精度。ROI系数字段与点击率字段的单位不同，按返回的指标定义解释。
- 刚启动、仅几个激活的高低ROI都不足以做稳定收益判断。七日数据未成熟时不宣称七日目标已达成。
- 平台出现激活和收入记录只证明已有回传数据，不能直接替代完整性和归因准确性验收。
- ROI目标值、复盘消耗和告警阈值应跟随该团队的业务要求。参考文件中的金额是可调整的提醒示例，不是平台标准或作者已授权的亏损上限。

## 凭证与连接

配置默认在`~/.config/oceanengine-ads/connection.json`，也可用`OCEANENGINE_MANAGEMENT_CONFIG`指定。用隐藏终端输入或管理员提供的本地文件接入；不索要用户在聊天粘贴Secret/Token/管理密钥，不提交配置、素材、日志或回执到Git。

签名请求只发到配置的HTTPS管理网关；禁用重定向。平台权限不足时报告具体缺失能力，不反复索取已有授权、不绕过访问限制。新用途超出现有网关功能时再做开发，不能把客户端的可配置性当成服务端已经支持任意账户或游戏。

## 巨量营销智擎版（UBMAX PRO）

创建先读[智擎版创建 JSON 与命令](references/ubmax-pro.md)。插件需 1.3.15 或更新；用 `ubmax-pro-schema` 获得无需连接的样例。

用 `ads.py --account 账户 ubmax-pro-projects` 读取智擎版项目，可用 `--project-id ID` 精确查找，或用 `--page` 翻页。要求账户已登记且绑定正确游戏、应用具备该接口权限。返回结果按当前游戏实例过滤，平台分页信息是账户级，不是当前游戏总数；一页为空不代表该游戏没有项目。标准 `list` 不查智擎版，智擎版项目也不自动纳入标准项目写操作。

用 `ads.py --account 账户 ubmax-pro-promotions --project-id ID` 查询智擎项目素材（按平台返回结构保留，不转换为普通广告单元）。网关先精确读取同账户同游戏的智擎项目，再调用[素材查询](https://open.oceanengine.com/labels/7/docs/1854927239666825)。

只有用户明确授权删除具体项目时，才用 `ads.py --account 账户 --run-id 唯一标识 ubmax-pro-delete-projects ID --confirm-delete`。先加全局 `--dry-run` 审阅计划。网关只接受明确 ID、确认标记和已暂停项目；任何一个目标在范围外或未暂停则整批停止。平台接收后逐项回读，异常查原 job，不盲目重试。不会先停投再删除。参见[项目删除接口](https://open.oceanengine.com/labels/7/docs/1740944781036608)。

签名操作分别为 `ubmax_pro_promotions`（account_id、project_id、可选 page 与 page_size）与 `ubmax_pro_delete_projects`（account_id、project_ids、confirm_delete=true）。创建使用独立 `ubmax-pro-new-project --args-file JSON`。JSON 只含 `name,budget,roi,roi_mode,videos,titles`；roi_mode 为 7d 或 30d，videos 每项含 video_id/video_cover_id，titles 是项目共享池，不支持每条视频独立手写文案。留用已登记游戏的审核通过调起链接和模板落地页。先使用全局 `--dry-run`，该模式仅做线上只读资产及调起链接核验和生成请求。

智擎预检使用 NORMAL / PROCEDURAL、立即开始及十年长期排期。实际提交需要用户确认账户、游戏、预算、ROI、素材、标题及创建后暂停行为，使用全局 `--run-id` 和子命令 `--accept-create-then-pause`。平台分两次请求完成创建和暂停，期间可能开始投放。旧 `--accept-scheduled-then-pause` 保留未来 14 日开始、15 日结束的兼容行为。平台忽略排期、暂停失败或创建返回超时均有风险；发生不确定时按原任务、项目名和排期在后台核对，禁止用新项目名重建，必要时在开始日前人工暂停。建投回执仅核验项目状态及关键设置，素材另用查询核对。未提供独立“暂停新增单元”接口；初始共享素材随项目一次提交。

智擎创建支持最多100条视频清单，实际平台限额以响应为准。已有智擎项目追加视频用 `ubmax-pro-add-materials --project-id ID --videos-file PATH`，配全局 `--account`、稳定 `--run-id`。按操作参考核对追加前后视频数及部分成功回执。

查找可复用视频素材时用 `video-materials --page 1 --page-size 100` 读取账户素材库，带全局 `--account`。平台状态缺失返回null，按page_info分页读取。

智擎项目启用/暂停用 `ubmax-pro-status PROJECT_ID --status ENABLE|DISABLE`，明确账户及目标，带稳定run-id。回读opt_status一致后才报告完成。

暂停标准广告中的视频素材用 `material-status PROMOTION_ID --material-ids MID --status DISABLE`，配全局账户与稳定run-id。使用广告内material_id，不向update_ad.video_material_list塞material_opt_status。

## 抖音号评论

评论列表按巨量官方接口的 `advertiser_id` 读取，并用已授权 `aweme_id` 限定视频作者。单账户读取需明确 `--account`；`aweme-comments --all-configured-accounts` 会逐个检查本机连接配置中的广告账户，只汇总当前授权了该抖音号的账户，结果按 advertiser_id 分组。它不是平台单次跨账户查询。

```sh
python3 "$S/scripts/ads.py" --account cz87 aweme-comments --aweme-id 64941333853 \
  --start-date 2026-11-01 --end-date 2026-11-27 --page 1 --page-size 50
python3 "$S/scripts/ads.py" aweme-comments --all-configured-accounts --aweme-id 64941333853 \
  --start-date 2026-11-01 --end-date 2026-11-27
```

查询日期必须是 `YYYY-MM-DD`，时间跨度不超过三个月；可用 `--item-id` 或 `--ad-id` 进一步过滤。列表保留平台字段，包括 `comment_id`、`item_id`、`promotion_id`、`text`、`create_time`、`like_count`、`reply_count`、`is_stick` 与 `hide_status`。

隐藏评论使用 `aweme-comment-hide`，它调用平台隐藏接口，**不会永久删除评论**。必须选广告账户、使用稳定 `--run-id` 并带 `--confirm-hide`。回复和置顶/取消置顶也必须选账户及稳定 `--run-id`：

```sh
python3 "$S/scripts/ads.py" --account cz87 --run-id comment-hide-unique-001 \
  aweme-comment-hide --aweme-id 64941333853 --comment-ids 123456789 --confirm-hide
python3 "$S/scripts/ads.py" --account cz87 --run-id comment-reply-unique-001 \
  aweme-comment-reply --aweme-id 64941333853 --comment-id 123456789 --text '感谢支持！'
python3 "$S/scripts/ads.py" --account cz87 --run-id comment-pin-unique-001 \
  aweme-comment-top --aweme-id 64941333853 --comment-id 123456789 --top
```

支持 `--dry-run` 预览写操作。写回执只报告平台已接受，不代表已读回验证；之后用相同账户、抖音号、日期及过滤条件重新读取列表核实 `hide_status` / `is_stick`。平台应用还需具备评论管理 OAuth scope；scope 缺失时接口会返回平台拒绝，需由应用管理员在巨量开放平台开通，既有抖音授权不等于已授权评论权限。评论回复/隐藏/置顶由 advertiser_id 隔离，修改时必须选择列表结果对应的账户。
