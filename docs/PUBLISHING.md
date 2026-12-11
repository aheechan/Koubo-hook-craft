# GitHub 发布

## 1. 版本

```text
Release: v0.1.74
Skill:   v174
```

## 2. 发布前检查

```text
python -m unittest discover -s tests -q
```

要求：

```text
10 tests OK
```

不要提交：

```text
.env
secrets/
Agent_Work/
VO_render/
VO_face render/
*.mp3
*.wav
*.mp4
*.png
*.jpg
```

## 3. 初始化仓库

```bash
cd Koubo-hook-craft
git init
git add .
git commit -m "release: koubo-hook-craft v0.1.74"
git branch -M main
git remote add origin https://github.com/aheechan/Koubo-hook-craft.git
git push -u origin main
```

## 4. 打标签

```bash
git tag -a v0.1.74 -m "Koubo-hook-craft v0.1.74"
git push origin v0.1.74
```

## 5. GitHub Release

在 GitHub 创建 release：

```text
Tag: v0.1.74
Title: Koubo-hook-craft v0.1.74
```

附件：

```text
Koubo-hook-craft_v0.1.74.zip
```

## 6. 另一台设备更新

```bash
git fetch --tags
git checkout v0.1.74
python -m pip install -r requirements.txt
python scripts/check_credentials.py
```

## 7. 注意

```text
不要把 API token 写进 README
不要把项目媒体目录提交进 Git
不要把 Agent_Work/state 里的真实项目状态提交
```
