"""
修复图片绑定：根据实际文件重新匹配
问题：
1. JSON中image路径错误（题1绑的是无后缀_001，而实际文件从_002开始）
2. 部分题号重复（两个Word源文件导致章节重复）
3. 需要重新生成正确的image绑定
"""
import json, os, re

base = r'D:\shengdi-tiku'
img_dir = os.path.join(base, 'images')

# 步骤1：建立章节名→实际图片文件的映射
chapter_images = {}
for fname in sorted(os.listdir(img_dir)):
    if not fname.endswith(('.png','.jpg','.jpeg')):
        continue
    # 提取章节名（去掉学科前缀和序号后缀）
    # 格式: biology_10、人体血液循环的组成和功能_002.png
    # 去掉学科前缀
    name = fname.replace('biology_', '').replace('geography_', '')
    # 去掉序号后缀 _数字
    chapter_name = re.sub(r'_\d+(\.[^.]+)$', r'\1', name)
    chapter_name = chapter_name.rsplit('.', 1)[0]  # 去掉 .png 后缀
    if chapter_name not in chapter_images:
        chapter_images[chapter_name] = []
    chapter_images[chapter_name].append(fname)

print(f'发现 {len(chapter_images)} 个章节')

# 步骤2：修复JSON - 重新生成题目
def fix_questions(sub):
    json_path = os.path.join(base, sub, 'questions.json')
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    fixed_count = 0
    # 按章节处理
    for ch_name in list(set(q['chapter'] for q in data)):
        ch_questions = [q for q in data if q['chapter'] == ch_name]
        if ch_name not in chapter_images:
            print(f'  [WARN] 章节无图片: {ch_name}')
            continue

        img_files = sorted(chapter_images[ch_name])
        # 找到该章节的图片文件（去掉序号后缀后第一个）
        # 图片按序号排列，题目按题号排列
        # 匹配规则：题号小的用序号小的图片

        # 找该章节的看图题题号
        img_question_nums = []
        for q in ch_questions:
            if any(k in q['question'] for k in ['如图', '图1', '图2', '图3', '下图', '读图']):
                img_question_nums.append(q['number'])

        if not img_question_nums:
            continue

        print(f'  章节: {ch_name} ({len(ch_questions)}题, {len(img_question_nums)}道图)')
        print(f'    看图题题号: {img_question_nums}')
        print(f'    图片文件: {img_files[:5]}...')

        # 分配图片给看图题
        for i, q_num in enumerate(sorted(img_question_nums)):
            if i < len(img_files):
                # 对应图片文件
                img_file = img_files[i]
                for q in ch_questions:
                    if q['number'] == q_num:
                        q['image'] = img_file
                        fixed_count += 1
                        print(f'    题{q_num} -> {img_file}')
            else:
                print(f'    题{q_num} 无图片可分配')

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f'  {sub} 修复 {fixed_count} 道题的图片绑定')
    return fixed_count

total = fix_questions('bio')
total += fix_questions('geo')
print(f'\n总计修复 {total} 道题的图片绑定')