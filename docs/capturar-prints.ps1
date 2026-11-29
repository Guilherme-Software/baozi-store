# Capturador de prints do Postman para o trabalho da Baozi Store.
#
# Vigia a area de transferencia: cada vez que voce tira um print com
# Win + Shift + S, a imagem e salva em docs\prints com o nome da proxima etapa.
# No final, gera o PDF de entrega automaticamente.
#
# Uso:  powershell -STA -ExecutionPolicy Bypass -File docs\capturar-prints.ps1
#
# Se errar um print, apague o arquivo correspondente em docs\prints e rode de novo:
# as etapas que ja tem arquivo sao puladas.

param(
    [string]$LinkRepo = "https://github.com/Guilherme-Software/baozi-store"
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -Namespace Win32 -Name Clip -MemberDefinition @'
[DllImport("user32.dll")]
public static extern uint GetClipboardSequenceNumber();
'@

$pasta = Join-Path $PSScriptRoot "prints"
if (-not (Test-Path $pasta)) { New-Item -ItemType Directory -Path $pasta | Out-Null }

$etapas = @(
    @{ Arq = "01-post-cliente.png";   Req = "1. Cliente  >  POST - Criar cliente";
       Ver = "201 Created, id 1, nome Guilherme5251108" },
    @{ Arq = "02-post-produto.png";   Req = "2. Produto  >  POST - Criar produto";
       Ver = "201 Created, id 1, nome Baozi de Porco" },
    @{ Arq = "03-post-pedido.png";    Req = "3. Pedido   >  POST - Criar pedido";
       Ver = "201 Created, id 1, quantidade 6" },
    @{ Arq = "04-get-clientes.png";   Req = "1. Cliente  >  GET - Listar todos os clientes";
       Ver = "200 OK, lista com o Guilherme5251108" },
    @{ Arq = "05-get-produtos.png";   Req = "2. Produto  >  GET - Listar todos os produtos";
       Ver = "200 OK, lista com o Baozi de Porco" },
    @{ Arq = "06-get-pedidos.png";    Req = "3. Pedido   >  GET - Listar todos os pedidos";
       Ver = "200 OK, lista com o pedido de 6 unidades" },
    @{ Arq = "07-get-cliente-id.png"; Req = "1. Cliente  >  GET - Consultar cliente por ID";
       Ver = "200 OK, cliente de id 1" },
    @{ Arq = "08-get-produto-id.png"; Req = "2. Produto  >  GET - Consultar produto por ID";
       Ver = "200 OK, produto de id 1" },
    @{ Arq = "09-get-pedido-id.png";  Req = "3. Pedido   >  GET - Consultar pedido por ID";
       Ver = "200 OK, pedido de id 1" },
    @{ Arq = "10-delete-cliente.png"; Req = "1. Cliente  >  DELETE - Excluir cliente";
       Ver = "204 No Content";
       Antes = "ANTES, rode SEM print: 1. Cliente > POST - Criar segundo cliente (para o DELETE)" },
    @{ Arq = "11-delete-produto.png"; Req = "2. Produto  >  DELETE - Excluir produto";
       Ver = "204 No Content";
       Antes = "ANTES, rode SEM print: 2. Produto > POST - Criar segundo produto (para o DELETE)" },
    @{ Arq = "12-delete-pedido.png";  Req = "3. Pedido   >  DELETE - Excluir pedido";
       Ver = "204 No Content";
       Antes = "ANTES, rode SEM print: 3. Pedido > POST - Criar segundo pedido (para o DELETE)" }
)

function Escrever-Cabecalho {
    Clear-Host
    Write-Host ""
    Write-Host "  CAPTURADOR DE PRINTS - BAOZI STORE" -ForegroundColor Cyan
    Write-Host "  Em cada etapa: abra a requisicao no Postman, clique Send e tire o print"
    Write-Host "  com Win + Shift + S mostrando a URL, o corpo e a resposta com o status."
    Write-Host "  A imagem e salva sozinha. Feche esta aba (Ctrl+C) para interromper."
    Write-Host ""
}

Escrever-Cabecalho
$ultimaSequencia = [Win32.Clip]::GetClipboardSequenceNumber()
$total = $etapas.Count
$numero = 0

foreach ($etapa in $etapas) {
    $numero++
    $destino = Join-Path $pasta $etapa.Arq

    if (Test-Path $destino) {
        Write-Host ("  [{0,2}/{1}] {2}  ja existe, pulando" -f $numero, $total, $etapa.Arq) -ForegroundColor DarkGray
        continue
    }

    Write-Host ""
    Write-Host ("  [{0,2}/{1}] {2}" -f $numero, $total, $etapa.Req) -ForegroundColor Yellow
    if ($etapa.Antes) {
        Write-Host ("          {0}" -f $etapa.Antes) -ForegroundColor Magenta
    }
    Write-Host ("          Esperado: {0}" -f $etapa.Ver)
    Write-Host  "          Aguardando o print..." -ForegroundColor DarkGray

    while ($true) {
        Start-Sleep -Milliseconds 300
        $sequencia = [Win32.Clip]::GetClipboardSequenceNumber()
        if ($sequencia -eq $ultimaSequencia) { continue }
        $ultimaSequencia = $sequencia

        $imagem = $null
        for ($tentativa = 0; $tentativa -lt 5 -and -not $imagem; $tentativa++) {
            try {
                if ([System.Windows.Forms.Clipboard]::ContainsImage()) {
                    $imagem = [System.Windows.Forms.Clipboard]::GetImage()
                }
            } catch {
                Start-Sleep -Milliseconds 150
            }
        }
        if (-not $imagem) { continue }

        $imagem.Save($destino, [System.Drawing.Imaging.ImageFormat]::Png)
        $imagem.Dispose()
        try { [console]::Beep(880, 150) } catch {}
        Write-Host ("          Salvo: {0}" -f $etapa.Arq) -ForegroundColor Green
        break
    }
}

Write-Host ""
Write-Host "  Todos os prints capturados. Gerando o PDF..." -ForegroundColor Cyan
Push-Location $PSScriptRoot
try {
    python -I gerar_pdf.py $LinkRepo
} finally {
    Pop-Location
}

$pdf = Join-Path $PSScriptRoot "Trabalho-Desenvolvimento-Web-Back-End.pdf"
if (Test-Path $pdf) {
    Write-Host ""
    Write-Host "  PDF pronto: $pdf" -ForegroundColor Green
    Start-Process $pdf
}
