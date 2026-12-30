<div align="center">

# NavIoT 插件市场

**在 NavIoT 插件中心发现、安装和更新插件**

[![最新版本](https://img.shields.io/github/v/release/wfu-work/naviot-plugins-market?label=Release)](https://github.com/wfu-work/naviot-plugins-market/releases/latest)
[![发布检查](https://github.com/wfu-work/naviot-plugins-market/actions/workflows/publish.yml/badge.svg)](https://github.com/wfu-work/naviot-plugins-market/actions/workflows/publish.yml)
[![签名](https://img.shields.io/badge/Ed25519-签名验证-2366c3)](market.pub)

[最新索引](https://github.com/wfu-work/naviot-plugins-market/releases/latest/download/index.json) · [索引签名](https://github.com/wfu-work/naviot-plugins-market/releases/latest/download/index.json.sig) · [历史版本](https://github.com/wfu-work/naviot-plugins-market/releases)

</div>

这里提供 NavIoT 官方插件的签名安装包，涵盖设备接入、GNSS 解算、测量算法、三维模型、监测应用、通知和运维。下载公开发行版无需 GitHub 账号。插件源码和构建环境由私有工程维护。

## 在 NavIoT 中安装

1. 使用管理员账号打开 **插件中心**，点击 **刷新市场**。
2. 打开插件详情，核对实现状态、版本、依赖和权限，点击 **安装**。
3. 完成参数配置和企业授权，点击 **启动插件**。升级或卸载前请先暂停插件。

宿主按**服务端**平台选择安装包。桌面内嵌模式使用本机平台，远程模式使用服务器平台。

| 系统 | 处理器 | 安装包标识 |
| --- | --- | --- |
| macOS | Apple 芯片 | `darwin-arm64` |
| Linux | x86-64 | `linux-amd64` |
| Linux | ARM64 | `linux-arm64` |

## 市场地址

使用新版 NavIoT 的默认设置即可。需要显式指定源时，在服务端启动前设置以下环境变量。

```sh
export NAVIOT_PLUGIN_INDEX=https://github.com/wfu-work/naviot-plugins-market/releases/latest/download/index.json
```

每个 [Release](https://github.com/wfu-work/naviot-plugins-market/releases) 都包含完整的市场快照。搭建镜像时，下载同一版本的 `index.json`、`index.json.sig` 和索引引用的全部 `.nvpkg`，保持原始文件名和内容，放在同一个 HTTPS 目录下。GitHub 自动生成的源码压缩包只包含公开仓库文件。

## 发布和验证

私有构建流程编译各平台插件，生成 Ed25519 签名，检查安装包内容并执行原生启动测试。公开工作流独立核验签名、平台、文件名、大小和 SHA-256，全部通过后才将草稿发布为最新版本。发布序号用来防止目录回退。

维护者也可以将已签名的完整文件集上传到发行草稿，然后在 [Publish signed market](https://github.com/wfu-work/naviot-plugins-market/actions/workflows/publish.yml) 中选择 **Run workflow**，从 `main` 输入该草稿的版本标签。工作流会重新下载并校验全部附件，通过后再公开。请勿上传私钥、环境配置或源码。

> [!IMPORTANT]
> 宿主内置受信任的公钥。这里的 [market.pub](market.pub) 供核对使用。验签失败时，请检查镜像完整性和宿主版本，切勿用下载到的公钥自动替换信任配置。原生插件以服务端账号的权限运行，安装前请核实来源和权限。
