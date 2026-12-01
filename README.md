Portugues Abaixo

# Trocaí — Hardware Benchmark AI

**Intelligent hardware analysis for used laptops.**

Trocaí Hardware Benchmark AI is a Python-based tool designed to analyze the hardware specifications of used laptops and generate technical reports in PDF format. It is part of **Trocaí**, a sustainable C2C marketplace for used laptops designed for the city of Recife, Pernambuco, Brazil.

The goal is to increase transparency in used-device transactions by providing technical information that helps buyers and sellers evaluate their equipment.

## About the Project

The sale of used laptops often involves challenges related to the reliability of information provided in listings. The lack of verifiable technical data can make it difficult to assess a device's condition and undermine trust between buyers and sellers.

Trocaí Hardware Benchmark AI addresses this problem by automatically collecting and analyzing hardware information, transforming the collected data into a technical PDF report that can be attached to the seller's listing on the marketplace.

Data collection is restricted exclusively to hardware information, and the application is executed under a consent agreement.

## Features

- **Hardware Detection:** Automatically identifies the laptop's hardware specifications.
- **Intelligent Analysis:** Evaluates collected information to assist in assessing the device's overall condition.
- **Technical Reports:** Generates PDF documents containing the analysis results.
- **Graphical User Interface:** Provides access to the application's features through a desktop interface.
- **Local API:** Connects the graphical interface to the analysis engine.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Local API development |
| Machine Learning | Intelligent analysis of hardware information |
| Requests | Communication with the API |
| Tkinter / PyQt | Graphical user interface development |

> The technologies listed above represent the project's planned or implemented technology stack. The libraries actually used should be confirmed against the current source code.

## Project Structure

```text
device_ai_api/
├── frontend/
│   └── main_window.py       # Graphical user interface
├── data/
│   └── relatorios/          # Generated PDF reports
├── testar.py                # API testing script
└── ...                      # Additional system modules
```

## Installation and Usage

### Prerequisites

- Python 3.10 or higher
- Git
- Python virtual environment

### 1. Clone the Repository

```bash
git clone https://github.com/GabrielTeixe/trocai-hardware-benchmark-ai.git
```

### 2. Navigate to the Project Directory

```bash
cd trocai-hardware-benchmark-ai/device_ai_api
```

### 3. Create and Activate a Virtual Environment

**On Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**On Linux or macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the API

```bash
uvicorn main:app --port 8000
```

Keep the terminal open while using the application.

> This command assumes the API module is named `main.py` and the FastAPI instance is defined as `app`. Adjust the command according to the actual project structure.

### 6. Run the Application

In another terminal, with the virtual environment activated, run one of the following options.

**API Test:**

```bash
python testar.py
```

**Graphical Interface:**

```bash
python frontend/main_window.py
```

Generated reports are stored in the `data/relatorios/` directory.

## Troubleshooting

| Issue | Possible Solution |
|---|---|
| `ConnectionRefusedError` on port 8000 | Make sure the API is running and that the configured port matches the one used by the application. |
| `uvicorn` command not found | Activate the virtual environment and install the project dependencies. |
| Dependency installation errors | Check your Python version and ensure the `requirements.txt` file is up to date. |
| Reports are not generated | Check write permissions and ensure the output directory exists. |

To manually install the main API dependencies:

```bash
pip install fastapi uvicorn
```

## 📄 License

This project uses a **Dual Licensing** model:

- **Educational & Non-Commercial Use (Free):** You may freely use, study, modify, and share this code for educational, academic, research, or non-profit personal projects under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0).
- **Commercial & Financial Use (Paid):** If you wish to use this code in commercial projects, financial products, paid services, or within for-profit companies, you must purchase a **Commercial License**. Contact [gteixseveriano@gmail.com](mailto:gteixseveriano@gmail.com) for licensing inquiries.

---

Developed as part of the Trocaí initiative, which aims to promote the reuse of electronic equipment and encourage a more sustainable economy.

---

# 🇧🇷 Versão em Português

# Trocaí — Hardware Benchmark AI

**Análise inteligente de hardware para notebooks usados.**

O Trocaí Hardware Benchmark AI é uma ferramenta desenvolvida em Python para analisar as especificações de hardware de notebooks usados e gerar relatórios técnicos em PDF. A solução integra o **Trocaí**, um marketplace C2C sustentável de notebooks usados, idealizado para Recife, Pernambuco.

O objetivo é aumentar a transparência nas negociações de dispositivos usados, fornecendo informações técnicas que auxiliem compradores e vendedores na avaliação dos equipamentos.

## Sobre o Projeto

A comercialização de notebooks usados frequentemente apresenta desafios relacionados à confiabilidade das informações dos anúncios. A ausência de dados técnicos verificáveis pode dificultar a avaliação do estado do equipamento e comprometer a confiança entre compradores e vendedores.

O Trocaí Hardware Benchmark AI busca solucionar esse problema por meio da coleta e análise automatizada de informações de hardware, transformando os dados obtidos em um relatório técnico em PDF, que pode ser anexado ao anúncio do vendedor no marketplace.

A coleta é restrita exclusivamente a informações de hardware do dispositivo, e a execução do aplicativo é acompanhada de um termo de consentimento.

## Funcionalidades

- **Detecção de hardware:** identificação automatizada das especificações do notebook.
- **Análise inteligente:** avaliação das informações coletadas para auxiliar na identificação da condição geral do dispositivo.
- **Relatórios técnicos:** geração de documentos em PDF com os resultados da análise.
- **Interface gráfica:** acesso às funcionalidades por meio de uma aplicação desktop.
- **API local:** comunicação entre a interface gráfica e o motor de análise.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto |
| FastAPI | Desenvolvimento da API local |
| Machine Learning | Análise inteligente das informações de hardware |
| Requests | Comunicação com a API |
| Tkinter / PyQt | Desenvolvimento da interface gráfica |

> As tecnologias da tabela representam a stack prevista ou utilizada no projeto. A confirmação das bibliotecas efetivamente implementadas deve ser feita conforme a versão atual do código.

## Estrutura do Projeto

```text
device_ai_api/
├── frontend/
│   └── main_window.py       # Interface gráfica
├── data/
│   └── relatorios/          # Relatórios em PDF
├── testar.py                # Script de teste da API
└── ...                      # Demais módulos do sistema
```

## Instalação e Execução

### Pré-requisitos

- Python 3.10 ou superior
- Git
- Ambiente virtual Python

### 1. Clonar o Repositório

```bash
git clone https://github.com/GabrielTeixe/trocai-hardware-benchmark-ai.git
```

### 2. Acessar o Diretório do Projeto

```bash
cd trocai-hardware-benchmark-ai/device_ai_api
```

### 3. Criar e Ativar o Ambiente Virtual

**No Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**No Linux ou macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 4. Instalar as Dependências

```bash
pip install -r requirements.txt
```

### 5. Executar a API

```bash
uvicorn main:app --port 8000
```

Mantenha o terminal aberto enquanto utilizar a aplicação.

> O comando considera que o módulo da API se chama `main.py` e que a instância do FastAPI está definida como `app`. Ajuste o comando conforme a estrutura real do projeto.

### 6. Executar a Aplicação

Em outro terminal, com o ambiente virtual ativado, execute uma das opções abaixo.

**Teste da API:**

```bash
python testar.py
```

**Interface Gráfica:**

```bash
python frontend/main_window.py
```

Os relatórios gerados são armazenados no diretório `data/relatorios/`.

## Solução de Problemas

| Problema | Possível Solução |
|---|---|
| `ConnectionRefusedError` na porta 8000 | Verifique se a API está em execução e se a porta configurada corresponde à utilizada pela aplicação. |
| `uvicorn` não encontrado | Ative o ambiente virtual e instale as dependências do projeto. |
| Erro ao instalar dependências | Verifique a versão do Python e se o arquivo `requirements.txt` está atualizado. |
| Relatórios não são gerados | Verifique as permissões de escrita e a existência do diretório de saída. |

Para instalar manualmente as dependências principais da API:

```bash
pip install fastapi uvicorn
```

## 📄 Licença / License

Este projeto utiliza um modelo de **Licenciamento Duplo**:

- **Uso Educacional e Não Comercial (Gratuito):** Você pode usar, estudar, modificar e compartilhar este código livremente para projetos educacionais, acadêmicos, pesquisa ou uso pessoal sem fins lucrativos, nos termos da [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0).
- **Uso Comercial e Financeiro (Pago):** Se você deseja utilizar este código em projetos comerciais, produtos financeiros, serviços pagos ou dentro de empresas para fins lucrativos, é necessário adquirir uma **Licença Comercial**. Entre em contato pelo e-mail [gteixseveriano@gmail.com](mailto:gteixseveriano@gmail.com) para solicitar uma proposta.

---

This project uses a **Dual Licensing** model:

- **Educational & Non-Commercial Use (Free):** You may freely use, study, modify, and share this code for educational, academic, research, or non-profit personal projects under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0).
- **Commercial & Financial Use (Paid):** If you wish to use this code in commercial projects, financial products, paid services, or within for-profit companies, you must purchase a **Commercial License**. Contact [gteixseveriano@gmail.com](mailto:gteixseveriano@gmail.com) for licensing inquiries.

---

Desenvolvido como parte da proposta do Trocaí, uma iniciativa que busca promover a reutilização de equipamentos eletrônicos e incentivar uma economia mais sustentável.
