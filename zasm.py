# -*- coding: utf-8 -*-
# zasm.py - 64位元 RISC-V 中文主權彙編轉譯器 (V1.0)
import sys
import re

# 1. 指令映射字典 (ZAsm ➔ RISC-V standard)
INSTRUCTIONS = {
    "加": "add", "減": "sub", "與": "and", "或": "or", "異": "xor",
    "移左": "sll", "移右": "srl", "算右": "sra",
    "加常": "addi", "與常": "andi", "或常": "ori", "異常": "xori",
    "移左常": "slli", "移右常": "srli", "算右常": "srai",
    "取雙": "ld", "取字": "lw", "取半": "lh", "取節": "lb",
    "存雙": "sd", "存字": "sw", "存半": "sh", "存節": "sb",
    "等跳": "beq", "非等跳": "bne", "小跳": "blt", "大等跳": "bge",
    "跳返": "jal", "向返": "jalr",
    "載常": "li", "移": "mv", "回": "ret", "空度": "nop"
}

# 2. 暫存器映射字典 (ZAsm ➔ RISC-V standard)
REGISTERS = {
    "空": "x0", "返": "x1", "棧": "x2", "全": "x3", "線": "x4",
    "暫一": "x5", "暫二": "x6", "暫三": "x7", "幀": "x8", "存一": "x9",
    "甲": "x10", "乙": "x11", "丙": "x12", "丁": "x13", "戊": "x14",
    "己": "x15", "庚": "x16", "辛": "x17",
    "保一": "x18", "保二": "x19", "保三": "x20", "保四": "x21",
    "保五": "x22", "保六": "x23", "保七": "x24", "保八": "x25",
    "保九": "x26", "保十": "x27",
    "暫四": "x28", "暫五": "x29", "暫六": "x30", "暫七": "x31"
}

def translate_line(line):
    # 去除首尾空白
    stripped = line.strip()
    
    # 1. 處理空行
    if not stripped:
        return line
        
    # 2. 處理整行註釋
    if stripped.startswith("#"):
        return line

    # 3. 處理行內尾部註釋，分離代碼和註釋
    comment = ""
    if "#" in line:
        code_part, comment_part = line.split("#", 1)
        stripped = code_part.strip()
        comment = " # " + comment_part.strip()
    else:
        stripped = line.strip()

    # 4. 處理標籤 (例如 "迴圈:")
    if stripped.endswith(":"):
        # GNU Assembler 支持 UTF-8 標籤，所以中文標籤可以直接保留！
        return stripped + comment + "\n"

    # 5. 分離指令和參數 (以空格分開第一個詞)
    parts = re.split(r'\s+', stripped, 1)
    z_inst = parts[0]
    
    if z_inst in INSTRUCTIONS:
        en_inst = INSTRUCTIONS[z_inst]
        if len(parts) > 1:
            # 處理參數，移除所有空格，並按逗號分割
            args_str = parts[1].replace(" ", "")
            
            # 替換參數中的暫存器名稱 (支持 0(棧) 這種記憶體偏移寫法)
            for z_reg, en_reg in REGISTERS.items():
                args_str = re.sub(r'\b' + z_reg + r'\b', en_reg, args_str)
                
            return f"    {en_inst} {args_str}{comment}\n"
        else:
            return f"    {en_inst}{comment}\n"
            
    return line # 如果是不認識的指令，保持原樣（比如 .global 等彙編偽指令）

def compile_zasm(input_path, output_path):
    try:
        with open(input_path, 'r', encoding='utf-8') as f_in:
            lines = f_in.readlines()
            
        translated_lines = [translate_line(line) for line in lines]
        
        with open(output_path, 'w', encoding='utf-8') as f_out:
            f_out.writelines(translated_lines)
            
        print(f"【成功】ZAsm 轉譯完成！")
        print(f"  源文件: {input_path}")
        print(f"  目標文件: {output_path}")
    except Exception as e:
        print(f"【錯誤】編譯失敗: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("使用方法: python zasm.py <輸入文件.zasm> <輸出文件.s>")
        sys.exit(1)
    compile_zasm(sys.argv[1], sys.argv[2])