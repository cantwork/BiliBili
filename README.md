# BiliBili（Loon 专用）

这是基于 [ClydeTime/BiliBili](https://github.com/ClydeTime/BiliBili) 修改的个人分支，仅保留 **Loon** 配置。已移除 Surge、Quantumult X（QX）适配，以及皮肤/加载动画相关功能。

## 功能模块

| 模块 | 作用 |
| --- | --- |
| **BiliBiliDailyBonus** | 每日任务、Cookie 获取；可选大会员积分任务。此分支已按个人使用习惯跳过普通观看任务和自动投币。 |
| **BiliBiliCatchCookie** | 获取共享 Cookie。 |
| **BiliBili.Modified** | 修改个人账户信息及大会员相关响应展示；不包含皮肤功能。 |
| **BiliBili.Series** | 搜索、动态内容优化及广告过滤等规则。 |

各模块按需安装，不需要全部启用。

## 在 Loon 中安装

在 Loon 的插件管理中添加以下链接：

- [每日任务与 Cookie](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBiliDailyBonus.plugin)
- [共享 Cookie 获取](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBiliCatchCookie.plugin)
- [账户与会员信息修改](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBili.Modified.plugin)
- [搜索、动态优化与广告过滤](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBili.Series.plugin)

启用需要响应脚本的模块时，按 Loon 提示配置 HTTPS 解密，并将对应域名加入 MITM。各插件所需域名已写在插件文件的 MITM 段中。

## 每日任务设置

每日任务模块默认在每天 07:30 执行。可在 Loon 插件参数中调整执行时间，以及 APP Cookie、扫码 Cookie 和大会员积分任务开关。

- APP Cookie 与扫码 Cookie 两种获取方式不要同时启用。
- BoxJS 可用于调整每日任务的投币次数等脚本参数（本分支默认不执行自动投币）。
- 普通观看任务和自动投币调用已在本分支跳过；上游更新后会由同步脚本继续应用这些本地调整。

## 上游同步与本地修改

- 上游仓库：[ClydeTime/BiliBili](https://github.com/ClydeTime/BiliBili)
- 本仓库通过 GitHub Actions 定期合并上游更新，并在合并后重新应用本分支的清理规则。
- 冲突时优先保留本地版本；同一代码区块发生冲突时，可能需要人工检查上游的新功能是否值得移植。

## 说明

这是个人维护的 Loon 分支，功能和参数以仓库当前插件、脚本为准。上游说明、旧皮肤列表以及 Surge/QX 的使用说明不适用于本分支。
