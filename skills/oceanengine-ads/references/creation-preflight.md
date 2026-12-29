# 创建预检、素材核验与智擎视频开关

需要插件1.3.35与网关v11。以下命令的账户ID、素材ID和任务ID均需替换。全局参数写在子命令前。

## 标准创建和恢复预检

```sh
python3 "$S/scripts/ads.py" --account TARGET creation-preview \
  --operation new_campaign --args-file /absolute/path/request.json
python3 "$S/scripts/ads.py" --account TARGET creation-preview \
  --operation resume_creation --creation-id ORIGINAL_CREATION_ID
```

`request.json` 是标准创建请求，包含稳定 `creation_id`、`project` 和 `ad`；与 `new_campaign` 的网关结构一致。`new_ad` 仅含 `creation_id,project_id,ad`；`new_project`仅含`creation_id,project`。预检读取最终模板、游戏、资产、ROI可用性、头像、素材、卖点、落地页和触点，不创建父项目或广告。`ready`仅表示本次已检查项通过，仍以正式创建及平台回读为准。

```json
{
  "creation_id": "preview-example-001",
  "project": {"name":"Example paused project","budget":300,"roi_goal":0.8,"roi_mode":"7d"},
  "ad": {"name":"Example ad","video_id":"TARGET_VIDEO","cover_id":"TARGET_COVER","product_image_id":"TARGET_IMAGE"}
}
```

产品卖点逐条为6–9字，ASCII字符算半字。例如12个英文字符等于6字；报错包含字段、从0开始的索引、实际长度及模板版本。标准创建可使用完整 `ad.product_info`，CLI可用 `--product-info-file /absolute/path/product.json`；JSON内容与智擎的 `product_info` 相同，含 `titles,image_ids,selling_points`，三种类型字段可省略或使用CUSTOM。批量清单可逐行设置同名 `product_info`。

网关可由安装方按授权档案和app_id配置已验证源项目。创建与预检重新读取同档案同游戏的源项目，并逐字保留完整触点与查询参数。缺少映射、来源跨游戏、链接已改变都会阻止提交。此能力不授予历史项目写权限，也不允许客户端任意指定触点URL。遇到缺失映射，向维护者提供来源账户和项目ID即可，勿改URL尾号或用小游戏调起参数代替。

## 账户素材核验

```sh
python3 "$S/scripts/ads.py" --account TARGET material-check \
  --video-id VIDEO_ID --image-id COVER_ID --image-id PRODUCT_IMAGE_ID
python3 "$S/scripts/ads.py" --account TARGET material-check --name 'Exact filename.mp4'
```

可重复传参，每种最多100项。只查目标账户素材库；按名称时完整分页扫描至上限，并返回是否完整。封面可以由同户视频返回的video_cover_id确认；未找到、接口失败、达到分页上限须分别处理，不能当作可用。返回不代表投放审核通过。

素材仅存在于智擎来源项目时，可加 `--source-project-id PROJECT_ID`，核验其属于当前账户和登记游戏后按项目关联确认视频/封面，返回 `availability_basis: same_account_project_association`。这只证明同户项目中的关联可读，实际能否再次创建仍以平台写入和回读为准；不会从其他账户或其他游戏借用。

`update_ad` 可只提交 `promotion_materials.product_info` 的局部字段；配套网关会从同一广告读回并保留其他可写素材、标题、按钮、小程序和落地页的完整查询参数，随后按完整素材段更新。客户端 `edit-ad` 的原合并流程仍可使用。

## 智擎单个视频启停

```sh
python3 "$S/scripts/ads.py" --account TARGET --dry-run --run-id material-pause-001 \
  ubmax-pro-material-status PROJECT_ID --material-ids MATERIAL_ID --status DISABLE
python3 "$S/scripts/ads.py" --account TARGET --run-id material-pause-001 \
  ubmax-pro-material-status PROJECT_ID --material-ids MATERIAL_ID --status DISABLE
```

素材ID从同项目的 `ubmax-pro-promotions` 返回中读取，必须是视频的 `material_id`，每次1–20个。签名op为 `ubmax_pro_set_material_status`，请求键为 `project_id,material_ids,opt_status`。网关使用 `v3.0/oc_project/material/status/update/`，不是标准广告 `promotion_id` 接口。全量回读指定项目的视频，核对每条结果、其余视频状态及项目开关；不会按video_id全局修改其他项目。部分失败或不确定时保留逐条结果、原请求和审计，查原job，不换run-id重放。

## 限流与暂停边界

网关按上游接口共享节奏，读请求遇40100最多退避三次。仍受限时返回 `retry_at,retry_after_seconds`；写请求不重放，先查原任务与平台结果。

智擎当前没有已确认的创建即暂停字段，仍分创建和暂停两请求。采用未来排期后暂停可降低生效间隙风险；回执提供实际排期及暂停回读。暂停失败会标记 `attention_required`、保留项目ID及实际回读，必须在排期前处理原项目，不新建同名项目来代替。仅在明确批准的暂停样板中验收素材开关。

平台明确4xx拒绝、没有返回项目ID时，可以在纠正已确认问题后，使用原项目名、一个新的恢复run-id及 `ubmax-pro-new-project ... --resume-rejected`。服务端还会实时检查该名称在平台不存在。网络超时、已有项目ID、40100、名称已存在时均不允许借此重放。保留原回执和来源任务；这个开关不授权更改预算或ROI周期。

标准广告回读要求完整保留落地页原查询参数；仅兼容平台在末尾自动追加 `promotionid=__PROMOTION_ID__`，不会因为平台加了这个宏就重复创建。

事件资产的出价枚举可用，仍不代表已登记该ROI事件。预检返回 `roi_event_registration` / `event_registration` 中的缺失项；按明确目标运行 `ensure-game-events --roi-mode 7d` 或 `--roi-mode 30d`。前者核验激活8与7日变现575，后者核验激活8与30日变现608；只补缺失项，保留已有事件及回传方式，不发送模拟转化。

智擎预览还会列出 `same_strategy_existing_project_ids`。同标的/竞价策略已存在项目时，网关阻止再次创建，不能删除或暂停在投项目来腾出位置；改用其他账户需要相应业务授权。
