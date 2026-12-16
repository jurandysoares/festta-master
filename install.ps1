$ErrorActionPreference = "Stop"

# Configurações
$REPO = "https://github.com/jurandysoares/festta-master.git"
$WORKDIR = Join-Path $HOME "Documents\festta-master"

Write-Host "========================================"
Write-Host " Instalando e executando Festta TUI"
Write-Host "========================================"

# 1. Instala o uv
Write-Host "`n[1/6] Instalando astral-sh.uv..."

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    winget install --id astral-sh.uv --exact `
        --accept-package-agreements `
        --accept-source-agreements

    if ($LASTEXITCODE -ne 0) {
        throw "Falha na instalação do uv."
    }
}
else {
    Write-Host "uv já está instalado."
}

# 2. Atualiza o PATH da sessão atual
Write-Host "`n[2/6] Atualizando PATH..."

$env:Path = [System.Environment]::GetEnvironmentVariable(
    "Path", "Machine"
) + ";" + [System.Environment]::GetEnvironmentVariable(
    "Path", "User"
) + ";" + $env:Path

# Verifica o uv
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    throw "uv não encontrado no PATH. Reinicie o PowerShell e tente novamente."
}

uv --version

# 3. Clona o repositório
Write-Host "`n[3/6] Clonando o repositório..."

$PARENT = Split-Path $WORKDIR -Parent

New-Item -ItemType Directory -Force -Path $PARENT | Out-Null

if (-not (Test-Path (Join-Path $WORKDIR ".git"))) {
    git clone $REPO $WORKDIR

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao clonar o repositório."
    }
}
else {
    Write-Host "Repositório já existe."
}

# 4. Entra no diretório
Write-Host "`n[4/6] Entrando no diretório do projeto..."

Set-Location $WORKDIR

# 5. Cria o atalho na área de trabalho
Write-Host "`n[5/6] Criando atalho na área de trabalho..."

$ICON_PATH = Join-Path $WORKDIR "assets\festta.ico"
if (-not (Test-Path $ICON_PATH)) {
    throw "Ícone da aplicação não encontrado: $ICON_PATH"
}

$UV_PATH = (Get-Command uv -CommandType Application -ErrorAction Stop).Source
$DESKTOP_PATH = [System.Environment]::GetFolderPath("Desktop")
$SHORTCUT_PATH = Join-Path $DESKTOP_PATH "Festta.lnk"
$WScriptShell = New-Object -ComObject WScript.Shell
$Shortcut = $WScriptShell.CreateShortcut($SHORTCUT_PATH)
$Shortcut.TargetPath = $UV_PATH
$Shortcut.Arguments = "run main.py"
$Shortcut.WorkingDirectory = $WORKDIR
$Shortcut.IconLocation = "$ICON_PATH,0"
$Shortcut.Description = "Executar Festta - Fast student attendance"
$Shortcut.Save()

# 6. Executa a aplicação
Write-Host "`n[6/6] Executando Festta Master..."

uv run main.py

if ($LASTEXITCODE -ne 0) {
    throw "Falha na execução do Festta Master."
}