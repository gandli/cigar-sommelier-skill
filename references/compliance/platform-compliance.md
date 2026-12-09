# 平台发布合规基线

> 基准日 2026-12-09 ｜ 适用平台 SkillHub 与 WorkBuddy ｜ 本文件只记录平台规则，不替代法律意见。

## 1. 官方来源

- SkillHub 创作者服务协议：<https://rule.tencent.com/rule/202607210002>
- Skillhub 服务协议：<https://privacy.qq.com/document/preview/5bd4610b10f043d98df5dd69233cc3b3>
- SkillHub 产品隐私政策：<https://privacy.qq.com/document/preview/af7cf7a60e444f93a3fbff81c929cca8>
- SkillHub 官方发布校验脚本资源：<https://cloudcache.tencent-cloud.com/qcloud/tea/app/skillhub/assets/skill-hub.o54oiziw.js?max_age=31536000>
- WorkBuddy 技能市场：<https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market>
- WorkBuddy 权限模式：<https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Permission-Modes>
- 腾讯云 WorkBuddy 软件许可及服务协议：<https://rule.tencent.com/rule/202603180001>
- WorkBuddy 隐私保护指引：<https://privacy.qq.com/document/preview/771d9a58551449e9a7e7445ebfe04966>

## 2. SkillHub 硬性规则

- `SKILL.md` 必须存在且非空。
- `slug` 只允许小写字母、数字与连字符，长度 2–128，不能以连字符开头或结尾；发布后不可修改。
- `displayName` 不能为空；`version` 必须符合 `X.Y.Z`。
- 禁止上传二进制文件，包括但不限于 `.exe`、`.zip`、`.png`、`.jpg`、`.pdf`、`.pyc`、`.wasm`、`.DS_Store`。
- 单个包上限 10 MB，建议不超过 200 个文件；禁止 `..` 与反斜杠路径。
- 创作者必须完成实名认证；不得提交硬编码密钥、密码、个人身份信息等敏感信息。
- 平台会做内容合规、漏洞扫描和 AI 安全评估；低质、重复、描述不符或长期不可用的技能可能被下架。

## 3. 内容与行为规则

- 不得包含违法、暴力、赌博、毒品、淫秽、骚扰、诽谤、歧视、仇恨内容。
- 不得侵犯隐私、个人信息、知识产权或商业秘密；不得发布虚假、欺诈或误导性信息。
- 不得诱导越过平台交易、支付、下载或授权；不得未经授权抓取数据或发送商业推广。
- 高风险操作必须清楚提示、受权限控制，并需要人工确认。
- 医疗、法律、金融、投资、心理等输出不得冒充专业意见。
- 用户输入可能被发送至第三方模型服务；不得提交敏感个人信息、凭证或客户数据。

## 4. WorkBuddy 运行时规则

- 技能可能把输入内容发往第三方；用户需要校验来源、权限申请和脚本内容。
- 禁用技能不会修改技能包本身。
- AI 生成内容应进行显著标识。
- 企业用户处理终端用户个人数据前，应取得明确且单独的同意。
- 涉及未成年人的功能需要监护人同意与年龄适配。
- WorkBuddy 未发现单独的公开 Skill 发布规范；名称、文件与版本以 SkillHub 规则为准。

## 5. 本技能落地

- 所有 AI 生成输出标明 AI 整理属性；涉及健康、法律、投资、未成年人、真伪或购买渠道时，再声明不构成医疗、法律或投资建议。
- 输入可能被运行平台转发给第三方模型服务；技能本身不保存、不再分发、不跨用户合并。企业用户处理可识别客户数据前必须取得单独同意并脱敏。
- 涉及健康或新手场景时，明确吸烟有害健康，未成年人禁止吸烟。
- 不提供购买链接、联系方式、代购、带货或平台外交易路径。
- 图片输入只提取可见事实，不保存、不上传、不建图像库。
- 用户上传的台账、笔记与采购记录只用于当次整理，不训练、不再分发、不跨用户合并。
- 第三方品牌、价格、年份与配对数据只作为辅助核验，保留来源等级与基准日。
- 发布包只保留文本、JSON、YAML、SVG 与脚本，不加入被禁止的二进制文件。
