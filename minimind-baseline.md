# MiniMind local inference baseline

- Date: 2027-01-01
- Code and tokenizer revision: `4d7793dabe9a6251c610405baad33b22c21dad41`; tokenizer loaded from `model/`.
- Checkpoint: `out/full_sft_768.pth` ([upstream ModelScope revision `24a40130901f5229e841b41f0c070ebd95f3631d`](https://www.modelscope.cn/models/gongjy/minimind-3-pytorch/files)); verified SHA-256 `5b8c49f6c9d965092e651cafeeaeb8705558632b3fd4ac8ab319cbc5a3cbc4a0`.
- Environment: `minimind-dev`; Python 3.10.21, PyTorch 2.14.1+cu132, Transformers 4.57.6; NVIDIA GeForce RTX 3050 Laptop GPU.
- Command: `python eval_llm.py --load_from ./model --weight full_sft --hidden_size 768 --num_hidden_layers 8 --use_moe 0 --max_new_tokens 64 --device cuda:0`
- Settings: FP16 on CUDA, temperature 0.85, top-p 0.95, no conversation history or LoRA. The CLI chooses a random seed per question, so reruns may differ.

## 怎么打开这份文档和权重文件

这份说明文档的位置是 `E:\2026Interview\Minimind\minimind-baseline.md`。它是 Markdown 文本文件，可以这样打开：

- **用 VS Code 阅读（推荐）：**在 VS Code 中选择“文件 → 打开文件”，找到上述文件；打开后按 `Ctrl+Shift+V`，即可预览排版后的文档。
- **从 PowerShell 打开：**如果已安装 VS Code 且 `code` 命令可用，执行 `code "E:\2026Interview\Minimind\minimind-baseline.md"`。
- **用记事本查看原文：**在 PowerShell 执行 `notepad "E:\2026Interview\Minimind\minimind-baseline.md"`，也可以右键文件选择“打开方式 → 记事本”。

如果想打开的是下面的 `out/full_sft_768.pth`：它是 **PyTorch 二进制权重文件**，不能像 Markdown 一样用文本编辑器阅读。要使用它，让 `eval_llm.py` 加载即可：在 PowerShell 中进入项目根目录并激活 `minimind-dev` 环境后，执行本记录上方的 Command，启动后输入 `1`，再输入问题。程序会读取这份权重并生成回答。

## 第一跑的性质与具体权重文件

**本记录中的第一跑是本地推理基线测试，不是预训练，也没有进行本地微调。** 实际执行的是 `eval_llm.py`：加载已有模型参数，输入下面三道题并生成回答；这次运行没有更新参数，也没有生成新的训练权重。

本次加载的权重就是一个具体的 `.pth` 文件：

| 项目 | 本次实际使用的值 |
| --- | --- |
| 仓库内相对路径 | [`out/full_sft_768.pth`](out/full_sft_768.pth) |
| 本机绝对路径 | `E:\2026Interview\Minimind\out\full_sft_768.pth` |
| 来源与训练阶段 | 上游 ModelScope 发布的 **全参数监督微调（Full SFT）权重**，不是本次运行训练出来的文件；来源版本见上方 Checkpoint。 |
| 对应模型结构 | MiniMind-3 Dense，`hidden_size=768`、`num_hidden_layers=8`、`use_moe=0`；`768` 表示隐藏层宽度。 |
| 文件指纹（SHA-256） | `5b8c49f6c9d965092e651cafeeaeb8705558632b3fd4ac8ab319cbc5a3cbc4a0` |

命令中的 `--weight full_sft` 是文件名前缀。`eval_llm.py` 使用默认的 `--save_dir out`，结合 `--hidden_size 768` 和 `--use_moe 0`，拼出 `./out/full_sft_768.pth` 并加载。`--load_from ./model` 在本次原生 PyTorch 加载方式下用于读取分词器；模型结构由代码创建，模型权重来自上面的 `.pth` 文件。

如果问的是**从零训练流程的第一阶段**，那才是预训练：运行 `trainer/train_pretrain.py`，从随机初始化的模型权重开始学习预测下一个 token。默认标准结构的预训练权重输出为 `out/pretrain_768.pth`；[开发文档第 8.9 节](开发.md#89-第一次从零预训练)的小模型试跑预期输出为 `out/pretrain_smoke_256.pth`。这些是另一个训练流程的输出路径，不是本次基线使用或生成的文件。

## Fixed questions (stdin, after selecting `1`)

1. Python 的 list 和 tuple 有什么区别？请用两句话说明。
2. is 和 == 有什么区别？请给一个简单例子。
3. Python 中可变默认参数有什么坑？

## Raw stdout

~~~~text
Model Params: 63.91M
[0] 自动测试
[1] 手动输入
💬: 🧠: Python 的 `list` 和 `tuple` 都是 `list` 和 `tuple` 结构体，用于存储不同类型的对象，例如整数、浮点数、字符串、字典等。它们的主要区别在于它们的用途和功能：

1. **用途**：
   -

[Speed]: 47.34 tokens/s


💬: 🧠: 当然，这里是一个简单的例子，展示了两个概念的区别：

1. 概念：概念是用于描述概念或实体或概念的术语。它通常用来描述一种抽象的概念，例如在编程中，我们可以使用逻辑和算法来解决问题或编写程序。

2.

[Speed]: 76.64 tokens/s


💬: 🧠: 在Python中，可变默认参数有以下一些坑：

1. **输入验证**：Python的参数类型决定了可变参数的数量。在函数定义中，参数类型必须是数字，否则不能创建。

   ```python
   def get_value(self):
       return self.value

[Speed]: 79.01 tokens/s


💬: 
~~~~
