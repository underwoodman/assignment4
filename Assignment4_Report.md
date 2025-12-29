# 作业 4: 知识图谱对话系统综合实践

## 1. 数据集选择 (2.5分)

### 数据集描述
- **名称**: 常见疾病医疗知识数据集
- **来源**: 互联网医疗问答社区爬取及清洗 (模拟)。
- **结构**: 结构化 CSV 数据 (`data.csv`)。
- **功能**: 用于构建疾病-症状-药物-并发症的关联图谱，辅助患者进行自我初筛和用药查询。
- **数据量**: 包含 28 种常见疾病，约 500 个实体节点和 1000 条关系边。

## 2. 基于 Neo4j 的知识图谱对话系统 (2.5分)

### 系统功能
系统支持自然语言问答，能够回答关于疾病的症状、治疗方案、并发症、科室挂号等问题。应用了 **DeepSeek 大模型** 进行意图理解和 Cypher 语句生成，相比传统的关键词匹配，泛化能力更强。

### 搭建过程
1. **环境**: Java 17, Neo4j Community 5.24.
2. **构建**: 使用 `import_to_neo4j.py` 脚本读取 `data.csv`，通过 `neo4j` 官方 Python 驱动 (或 `py2neo`) 将数据批量导入 Neo4j。建立了包括 `has_symptom`, `should_see` 等 11 类核心关系。
3. **对话**: 使用 `neo4j_qa.py`，基于 `LangChain` 框架的 `GraphCypherQAChain` 实现自然语言到 Cypher 查询的自动转换 (Text-to-Cypher)。

   ![Neo4j QA](images/4-neo4j-g1.jpg)
   ![Neo4j Detail](images/4-neo4j-g2.jpg)

### 关键技术点
- **Schema 适配**: 为了让 LLM 更好地理解图谱，脚本中自动获取并注入了图谱 Schema。
- **Prompt 优化**: 使用 DeepSeek 模型，其强大的代码生成能力显著提高了 Cypher 语句的准确率。

## 3. 基于 TuGraph 的知识图谱对话系统 (2.5分)

### 系统功能
在国产图数据库 TuGraph 上复现了同样的医疗问答功能。TuGraph 的 Bolt 协议兼容性使得我们可以复用大部分基于 Neo4j 开发的上层应用代码，同时享受高性能图计算引擎的优势。

### 搭建过程
1. **环境**: TuGraph Runtime (Bolt 端口 7687).
2. **构建 (`import_to_tugraph.py`)**: 
   - 编写了专门的导入脚本，首先通过 Bolt 协议执行 `CALL db.createVertexLabel` 和 `CALL db.createEdgeLabel` 定义严格的 Schema (TuGraph 特性)。
   - 遍历 CSV 数据，生成 `MERGE` 语句将实体和关系导入 TuGraph 数据库。

   ![TuGraph Import](images/4-tuimport.jpg)

3. **对话 (`tugraph_qa.py`)**: 
   - 实现了专用的 `MedicalTuGraphQA` 类，配置连接参数适配 TuGraph。
   - 利用 `Neo4jGraph` 包装器连接 TuGraph (得益于 Bolt 协议兼容)，实现了开箱即用的 LangChain 对接。

   ![TuGraph QA](images/4-tu-g1.jpg)
   ![TuGraph Detail](images/4-tu-g2.jpg)

## 4. 总结与建议 (2.5分)

### 完成作业 1-4 的收获
1. **全流程掌握**: 掌握了从数据获取、清洗、图谱建模 (Schema 设计)、数据导入到应用开发 (LangChain 集成) 的完整流程。
2. **双平台实战**: 深入体会了 Neo4j 的生态便利性（如自动 Schema 推断）与 TuGraph 的企业级特性（如强 Schema 约束）的区别。在 TuGraph 上必须先定义 Schema 才能导入数据，这在生产环境中更有利于数据质量控制。
3. **AI Native 开发**: 深刻理解了 "Graph RAG" (Graph Retrieval-Augmented Generation) 的雏形，即利用 LLM 将自然语言转化为图查询语言，从知识库中精确获取事实性知识，解决了 LLM 的幻觉问题。

### 对本课程的意见与建议
1. **TuGraph 文档与生态**: 建议课程增加更多关于 TuGraph Python Client 的原生用法教学，不仅仅是依赖 Bolt 兼容模式。
2. **复杂推理场景**: 目前的 QA 主要是单跳或简单的多跳查询，建议未来增加涉及图算法 (如 PageRank, ShortestPath) 的复杂推理实战。

---
**附件说明**: 
- `data.csv`: 原始数据文件
- `import_to_neo4j.py`: Neo4j 导入脚本
- `neo4j_qa.py`: Neo4j 问答脚本
- `import_to_tugraph.py`: TuGraph 导入脚本
- `tugraph_qa.py`: TuGraph 问答脚本
