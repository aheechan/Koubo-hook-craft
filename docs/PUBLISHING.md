# GitHub 发布

## 1. 版本

```text
Release: v0.1.83
Skill:   v183
```

## 2. 发布前检查

```bash
python -m unittest discover -s tests -q
```

要求：

```text
Ran 14 tests
OK
```

## 3. 初始化

```bash
cd Koubo-hook-craft
git init
git add .
git commit -m "release: koubo-hook-craft v0.1.83"
git branch -M main
git remote add origin https://github.com/aheechan/Koubo-hook-craft.git
git push -u origin main
```

## 4. 标签

```bash
git tag -a v0.1.83 -m "Koubo-hook-craft v0.1.83"
git push origin v0.1.83
```

## 5. GitHub Release

```text
Tag: v0.1.83
Title: Koubo-hook-craft v0.1.83
附件: Koubo-hook-craft_v0.1.83.zip
```

## 6. 另一台设备

```bash
git fetch --tags
git checkout v0.1.83
python -m pip install -r requirements.txt
python scripts/check_credentials.py
```

## 7. 不提交

```text
.env
secrets/
Agent_Work/
VO_render/
VO_face render/
delivery/
媒体文件
```
