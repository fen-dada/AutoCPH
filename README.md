# AutoCPH

在 Sublime Text 中接收 Competitive Companion 题目，用 cf 模板创建 C++ 文件，并为 FastOlympicCoding 生成样例。

## 安装

1. 打开 Sublime Text 的 Preferences → Browse Packages，在该目录下将仓库克隆为 AutoCPH 文件夹。
2. 在 Competitive Companion 的 Custom ports 中添加 12345。插件只监听 127.0.0.1。
3. 在 Sublime 中打开比赛文件夹，点击浏览器的 Competitive Companion 按钮。插件优先使用侧边栏第一个文件夹，其次使用当前文件目录，最后使用用户主目录。

## 模板和样例

- 新建文件时读取 Packages/User/snippet.sublime-snippet 中触发词为 cf 的模板。若没有该模板，使用随附的 cf.sublime-snippet.txt。要手动用 cf + Tab 展开，也可以把备用文件复制到 User 目录并去掉 .txt 后缀，注意保留已有模板。
- 自动生成支持数字占位符和简单默认值，不执行完整的 Sublime snippet 变量和变换。默认模板会读取测试组数 T，单组题请删掉读取 T 的语句。
- 再次导入同名题目会保留已有 .cpp，并重新生成 .cpp__tests，覆盖本地样例。
- 默认模板中的 dbg 使用 cout 和 format，调试输出会进入标准输出。使用支持范围格式化的 GNU C++23 编译器，添加 -DLOCAL 开启调试。提交时不定义 LOCAL。原生数组可用 dbg(span(a + 1, n)) 打印下标 1 到 n 的元素。

调试宏改编自 [euyogi 的 Codeforces 文章](https://codeforces.com/blog/entry/160288)。
