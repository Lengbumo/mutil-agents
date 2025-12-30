"""
代码生成器 - 根据专家输出生成项目代码
"""
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Any


class CodeGenerator:
    """代码生成器 - 将专家输出转换为实际代码文件"""

    def __init__(self, project_dir: str):
        """
        初始化代码生成器

        Args:
            project_dir: 项目输出目录
        """
        self.project_dir = Path(project_dir)
        self.project_dir.mkdir(parents=True, exist_ok=True)

    def generate_project(self, result: Dict[str, Any]) -> Dict[str, str]:
        """
        根据执行结果生成项目代码

        Args:
            result: orchestrator 执行结果

        Returns:
            Dict: 生成的文件列表
        """
        if not result.get("success"):
            return {}

        task_results = result.get("task_results", [])
        generated_files = {}

        # 按智能体类型处理输出
        for task_result in task_results:
            if not task_result.success:
                continue

            agent_type = task_result.data.get("agent_type", "") if task_result.data else ""
            output = task_result.output

            # 根据智能体类型生成相应的文件
            files = self._generate_by_agent_type(agent_type, output, result)
            generated_files.update(files)

        # 生成项目总览文档
        self._generate_overview(result, generated_files)

        return generated_files

    def _generate_by_agent_type(self, agent_type: str, output: str, result: Dict[str, Any]) -> Dict[str, str]:
        """根据智能体类型生成文件"""
        files = {}

        if agent_type == "product":
            files.update(self._generate_product_docs(output))
        elif agent_type == "ui":
            files.update(self._generate_ui_docs(output))
        elif agent_type == "frontend":
            files.update(self._generate_frontend_code(output))
        elif agent_type == "backend":
            files.update(self._generate_backend_code(output))
        elif agent_type == "testing":
            files.update(self._generate_test_code(output))
        elif agent_type == "data":
            files.update(self._generate_data_schema(output))

        return files

    def _generate_product_docs(self, output: str) -> Dict[str, str]:
        """生成产品文档"""
        docs_dir = self.project_dir / "docs"
        docs_dir.mkdir(exist_ok=True)

        file_path = docs_dir / "product_requirements.md"
        self._write_file(file_path, self._format_as_markdown(output))

        return {str(file_path): "产品需求文档"}

    def _generate_ui_docs(self, output: str) -> Dict[str, str]:
        """生成UI设计文档"""
        design_dir = self.project_dir / "design"
        design_dir.mkdir(exist_ok=True)

        file_path = design_dir / "ui_design.md"
        self._write_file(file_path, self._format_as_markdown(output))

        return {str(file_path): "UI设计文档"}

    def _generate_frontend_code(self, output: str) -> Dict[str, str]:
        """生成前端代码"""
        frontend_dir = self.project_dir / "frontend"
        frontend_dir.mkdir(exist_ok=True)

        files = {}

        # 尝试提取代码块
        code_blocks = self._extract_code_blocks(output)

        for i, (lang, code) in enumerate(code_blocks):
            # 根据语言确定文件扩展名
            ext = self._get_file_extension(lang)
            filename = f"component_{i + 1}.{ext}" if ext else f"snippet_{i + 1}.txt"
            file_path = frontend_dir / filename

            self._write_file(file_path, code)
            files[str(file_path)] = f"前端代码 - {filename}"

        # 保存完整的输出作为参考
        ref_file = frontend_dir / "architecture_reference.md"
        self._write_file(ref_file, self._format_as_markdown(output))
        files[str(ref_file)] = "前端架构参考"

        return files

    def _generate_backend_code(self, output: str) -> Dict[str, str]:
        """生成后端代码"""
        backend_dir = self.project_dir / "backend"
        backend_dir.mkdir(exist_ok=True)

        files = {}

        # 创建基本目录结构
        (backend_dir / "api").mkdir(exist_ok=True)
        (backend_dir / "models").mkdir(exist_ok=True)
        (backend_dir / "services").mkdir(exist_ok=True)

        # 提取代码块
        code_blocks = self._extract_code_blocks(output)

        for i, (lang, code) in enumerate(code_blocks):
            ext = self._get_file_extension(lang)

            # 根据内容类型决定存放位置
            if "model" in code.lower() or "schema" in code.lower():
                subdir = "models"
            elif "api" in code.lower() or "route" in code.lower():
                subdir = "api"
            elif "service" in code.lower():
                subdir = "services"
            else:
                subdir = "."

            file_path = backend_dir / subdir / f"module_{i + 1}.{ext}" if ext else backend_dir / f"snippet_{i + 1}.txt"
            self._write_file(file_path, code)
            files[str(file_path)] = f"后端代码 - {file_path.name}"

        # 保存架构文档
        arch_file = backend_dir / "architecture.md"
        self._write_file(arch_file, self._format_as_markdown(output))
        files[str(arch_file)] = "后端架构文档"

        return files

    def _generate_test_code(self, output: str) -> Dict[str, str]:
        """生成测试代码"""
        test_dir = self.project_dir / "tests"
        test_dir.mkdir(exist_ok=True)

        files = {}
        code_blocks = self._extract_code_blocks(output)

        for i, (lang, code) in enumerate(code_blocks):
            ext = self._get_file_extension(lang)
            filename = f"test_{i + 1}.{ext}" if ext else f"test_{i + 1}.txt"
            file_path = test_dir / filename

            self._write_file(file_path, code)
            files[str(file_path)] = f"测试代码 - {filename}"

        # 测试计划文档
        plan_file = test_dir / "test_plan.md"
        self._write_file(plan_file, self._format_as_markdown(output))
        files[str(plan_file)] = "测试计划"

        return files

    def _generate_data_schema(self, output: str) -> Dict[str, str]:
        """生成数据库模型"""
        data_dir = self.project_dir / "database"
        data_dir.mkdir(exist_ok=True)

        files = {}

        # 提取SQL代码块
        code_blocks = self._extract_code_blocks(output)

        for i, (lang, code) in enumerate(code_blocks):
            if lang in ["sql", "postgresql"]:
                file_path = data_dir / f"migration_{i + 1}.sql"
                self._write_file(file_path, code)
                files[str(file_path)] = f"数据库迁移 - {file_path.name}"

        # 数据模型文档
        model_file = data_dir / "schema.md"
        self._write_file(model_file, self._format_as_markdown(output))
        files[str(model_file)] = "数据模型文档"

        return files

    def _generate_overview(self, result: Dict[str, Any], generated_files: Dict[str, str]):
        """生成项目总览文档"""
        overview_path = self.project_dir / "README.md"

        project_plan = result.get("project_plan")
        project_name = project_plan.project_name if project_plan else "Generated Project"

        content = f"""# {project_name}

> 本项目由多智能体协同系统自动生成

## 项目概述

{project_plan.description if project_plan else '无描述'}

## 生成信息

- **生成时间**: {result.get('execution_id', 'N/A')}
- **执行耗时**: {result.get('execution_time', 0):.2f} 秒
- **总任务数**: {len(project_plan.tasks) if project_plan else 0}

## 项目结构

"""

        # 添加文件列表
        if generated_files:
            content += "### 生成的文件\n\n"
            for file_path, description in generated_files.items():
                rel_path = Path(file_path).relative_to(self.project_dir)
                content += f"- **{rel_path}** - {description}\n"

        content += "\n## 最终报告\n\n"
        content += result.get('final_report', '无报告')[:1000]
        content += "\n...\n\n"

        content += "---\n\n"
        content += "*由 [多智能体协同系统](https://github.com) 生成*\n"

        self._write_file(overview_path, content)

    def _extract_code_blocks(self, text: str) -> List[tuple[str, str]]:
        """从文本中提取代码块"""
        pattern = r"```(\w*)\n(.*?)```"
        matches = re.findall(pattern, text, re.DOTALL)
        return [(lang or "text", code.strip()) for lang, code in matches]

    def _get_file_extension(self, lang: str) -> str:
        """根据语言获取文件扩展名"""
        extensions = {
            "python": "py",
            "py": "py",
            "javascript": "js",
            "js": "js",
            "typescript": "ts",
            "ts": "ts",
            "jsx": "jsx",
            "tsx": "tsx",
            "html": "html",
            "css": "css",
            "sql": "sql",
            "json": "json",
            "yaml": "yaml",
            "yml": "yml",
            "markdown": "md",
            "md": "md",
            "bash": "sh",
            "shell": "sh",
            "java": "java",
            "go": "go",
            "rust": "rs",
            "cpp": "cpp",
            "c": "c",
        }
        return extensions.get(lang.lower(), "txt")

    def _format_as_markdown(self, text: str) -> str:
        """格式化为 Markdown"""
        return text

    def _write_file(self, file_path: Path, content: str):
        """写入文件"""
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

    def get_generated_files(self) -> List[str]:
        """获取已生成的文件列表"""
        if not self.project_dir.exists():
            return []

        files = []
        for path in self.project_dir.rglob("*"):
            if path.is_file():
                files.append(str(path.relative_to(self.project_dir)))
        return files
