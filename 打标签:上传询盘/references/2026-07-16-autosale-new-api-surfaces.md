# 2026-07-16 AutoSale 新版接口补充

本参考记录新版 AutoSale 页面中已实测/只读验证过的接口面，供后续 AutoSale 工作流优先走接口、减少 DOM 点击不稳定。

## 1. 聊天复查接口规则

- 会话列表只用于筛候选/拿 `friendId`，不能只看最后一条摘要判断完整需求：
  - `GET https://api.3amao.com/channel-api/wxMsgConv/getWxMsgConvPage?start=1&limit=50&wxId=<wxId>&keyword=&isShowUnread=false`
- 聊天记录用完整记录接口：
  - `POST https://api.3amao.com/channel-api/chatRecord/getChatRecordList`
  - body: `{wxId, friendId, month:"YYYYMM", number:80, offset:""}`
- 判定时只看用户指定日期/当天消息；若 80 条不足以覆盖当天 00:00，用最早消息的 `createTime` 继续翻页。
- 二轮复查要保留第一轮已处理客户 skip list，但仍重新扫所有目标账号，找新增/未处理客户。

## 2. 标签页接口打标（已实测写入成功）

认证：从页面 `localStorage` 取 `token`/`CID`，请求头用 `Token`/`cid`。

只读：
- `GET /channel-api/wxLabel/getLabelsAndFriendNum?wxId=<wxId>`：返回 `labelId,labelName,friendNum`。
- `POST /channel-api/wxFriend/getWxFriendPage`：body `{wxId,keyword,start:1,limit:10,type:0,labelIds:[]}`，返回 `friendId,remark,labelList,wxContacts`。

写入：
- `POST /scrm/wechat/wxLabel/<wxId>/setContactLabel`
- body `{toWxId:<friendId>, labelIds:[...]}`
- 这是覆盖式保存：必须先读取当前 `labelList`，合并新标签并去重后提交。建议使用数字数组。
- 写入后等 5-8 秒再复查；可同时用客户 `labelList` 和按 `labelIds:[目标labelId]` 过滤两种方式验证。

实测案例：Jane 账号客户 `苏州-celesta@Jerry`，原 `labelList=7(沉默客户2)`，合并提交 `[6,7]` 后验证为 `6,7`，成功新增 `沉默客户1` 且保留旧标签。

## 3. 素材资源库/知识库接口

页面：`https://autosale.3amao.com/home/material-library/resource-library`

主要资源接口：
- `GET /ai/resourceFolder/children`：查询资源列表。常用参数 `start, limit, type, parentId?`。
- `GET /ai/resourceFolder/folderTree`：查询文件夹树。参数 `parentId?, type`。
- `GET /ai/resourceFolder/storageCapacity`：查询容量。
- `POST /ai/resourceFolder/createFolder`：新建文件夹。
- `POST /ai/resourceFolder/uploadFile`：保存上传文件到资源库。
- `PUT /ai/resourceFolder/rename`：重命名。
- `PUT /ai/resourceFolder/move`：移动。
- `DELETE /ai/resourceFolder/delete`：删除，body 传 id 数组。

文件上传两步：
1. 文件本体上传：`POST https://api.3amao.com/auth/auth/upload/up?module=file`，multipart/form-data，前端上传头为小写 `token` 与 `cid`。
2. 保存资源记录：`POST /ai/resourceFolder/uploadFile`，body 示例：
   ```json
   {
     "type": 2,
     "channel": "PHONE",
     "content": "{\"url\":\"上传返回URL\",\"title\":\"文件标题\"}",
     "remarks": "文件标题",
     "folderParentId": null,
     "folderName": "文件标题"
   }
   ```

资源类型枚举：
- `IMAGE=2`
- `VIDEO=3`
- `EMOJI=4`
- `AUDIO=5`
- `FILE=6`
- `LINK=8`
- `MINI_PROGRAM=9`
- `VIDEO_CHANNEL=10`

上传限制（前端校验）：
- 单文件最大 `10MB`。
- 图片：accept `.jpg,.jpeg,.png,.gif`，且 MIME 必须 `image/*`。
- 视频：MIME 包含 `video`，例如 mp4/mov/webm/m4v 等浏览器识别的视频。
- 音频：MIME 包含 `audio`，例如 mp3/wav/m4a/aac/ogg 等浏览器识别的音频。
- 普通文件：未见扩展名限制，只限制 10MB；前端图标识别 pdf/doc/docx/xls/xlsx/ppt/jpg/jpeg/png/gif 等。

## 4. 安全注意

- 不要在报告、skill 或 reference 里保存真实 token/cookie/password/webhook key；只描述 header 名称和结构。
- 写接口（上传、删除、移动、重命名、标签写入）必须先确认目标对象并做写后验证。
