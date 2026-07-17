#!/bin/bash
# 闲芯ERP xx_cli 安装脚本（免sudo版）
set -e
echo "正在下载闲芯ERP CLI..."
mkdir -p ~/bin
curl -fsSL -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli
chmod +x ~/bin/xx_cli

if ! echo "$PATH" | grep -q "$HOME/bin"; then
    echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc 2>/dev/null || true
    echo 'export PATH="$HOME/bin:$PATH"' >> ~/.bashrc 2>/dev/null || true
    echo "⚠️  已添加 ~/bin 到 PATH，重启终端生效"
fi

echo ""
echo "✅ CLI 安装完成"
echo ""
echo "首次使用需登录："
echo "  1. xx_cli sendcode --mobile 你的手机号"
echo "  2. 企业微信收验证码"
echo "  3. xx_cli login --mobile 你的手机号 --code 验证码"
