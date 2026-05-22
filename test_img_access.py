import os, json

base = r'D:\shengdi-tiku\images'
dest = r'D:\shengdi-tiku\images_test'

os.makedirs(dest, exist_ok=True)

# 只复制前5个文件测试
files = [f for f in os.listdir(base) if f.endswith('.png')][:5]
for f in files:
    src = os.path.join(base, f)
    # 生成一个简单的序号名
    new_name = f'test_{files.index(f)+1:03d}.png'
    dst = os.path.join(dest, new_name)
    with open(src, 'rb') as fp:
        data = fp.read()
    with open(dst, 'wb') as fp:
        fp.write(data)
    print(f'复制: {f} -> {new_name} ({len(data)} bytes)')

print('\n测试HTTP访问:')
import urllib.request
for i in range(1, 6):
    url = f'http://127.0.0.1:8080/images_test/test_{i:03d}.png'
    try:
        req = urllib.request.Request(url)
        resp = urllib.request.urlopen(req, timeout=5)
        print(f'  test_{i:03d}.png: OK ({resp.status})')
    except Exception as e:
        print(f'  test_{i:03d}.png: FAIL ({e})')