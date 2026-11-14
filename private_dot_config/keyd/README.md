# keyd 个人系统映射

`default.conf` 是 `/etc/keyd/default.conf` 的版本化配置源。chezmoi 只将它部署到 `~/.config/keyd/default.conf`，不会自动提权或修改系统配置。管理员应用前先比较当前系统文件，保留后续独立改动并备份，再检查配置、安装到 `/etc/keyd/default.conf` 并执行 `keyd reload`。

- Caps Lock 恢复为原来的双用途：轻按 Esc，按住配合其他键时为 Ctrl；不再切换大写锁定。
- 保留 Fievel 虚拟键盘／指针排除，避免输入回路。
- Fievel 当前仍配置 Caps Lock 激活，但经过 keyd 后不会收到该键。此映射不调整 Fievel 配置或服务；以后若要重新使用，先改用空闲的激活键。
- 不交换原 Esc 键，也不更改其他桌面快捷键。

检查与手工部署：

```sh
chezmoi apply -- ~/.config/keyd
keyd check ~/.config/keyd/default.conf
# 确认与 /etc/keyd/default.conf 的差异并备份后，由管理员执行：
sudo install -o root -g root -m 0644 ~/.config/keyd/default.conf /etc/keyd/default.conf
sudo keyd reload
```

本次恢复的实体键盘事件注入验证只证明 keyd 转换链路，不代替用户手动按键验收。
