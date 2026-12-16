# festta-master

Festta's (Fast student attendance) Master App

## Menu

1. Iniciar aula
2. Finalizar aula

## Install

No PowerShell do Windows, baixe o script de instalação, confira seu conteúdo e
execute-o:

```powershell
$installScript = Join-Path $env:TEMP "festta-install.ps1"
Invoke-WebRequest `
  -Uri "https://raw.githubusercontent.com/jurandysoares/festta-master/main/install.ps1" `
  -OutFile $installScript
Get-Content $installScript
& $installScript
```

Revise o script antes de executá-lo. Ele instala o `uv` com o `winget` caso
necessário, clona o repositório em `Documents\festta-master`, cria um atalho na
área de trabalho e inicia o aplicativo. Não use `Invoke-Expression` (`iex`)
para executar o conteúdo remoto diretamente, pois isso impede a inspeção prévia
do script.

## Executar

Com o ambiente do projeto instalado, inicie a interface no terminal:

```powershell
uv run main.py
```

O aplicativo exibe **Iniciar aula** inicialmente. Após iniciar, exibe
**Finalizar aula**; ao finalizar, o aplicativo é encerrado. O estado é mantido
somente enquanto a aplicação está aberta. Para iniciar, o aplicativo lê
`~/.config/festta-master/festta-conf.json`; se o arquivo não existir, executa
`festta-master-conf.ps1` com PowerShell e envia os dados ao serviço de regência.

## Logs

Os eventos de início e encerramento do aplicativo, erros e transições de estado
são registrados em `~/.config/festta-master/festta-master-log-<usuário>.log`.

## Prompt

Inicialmente, o seguinte prompt foi passado para o Copilot:

> Faça uma aplicação tui com a biblioteca textual do Python. Esta aplicação será usado por um docente. Inicialmente, ela terá 2 botões, que serão exibidos, em sequência: Iniciar aula; Finalizar aula. O comportamento do aplicativo será baseado em máquina de estados finita. Estados:​‌
>
> 1. Sem aula;​‌
> 2. Aula iniciada (Após docente pressionar o botão "Iniciar aula"); e​‌
> 3. Aula finalizada (Após docente pressionar o botão "Finalizar aula").