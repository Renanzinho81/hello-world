# hello-world

Aplicação FastAPI para gerar cobranças Pix via Inter, exibir o QRCode e acompanhar o status até a confirmação de pagamento.

## Pré-requisitos
- Python 3.11+
- Certificado cliente gerado no portal do Inter (formato `.p12` ou `.pem`)
- Credenciais OAuth e chave Pix configuradas na conta PJ

## Variáveis de ambiente
Defina as credenciais em um arquivo `.env` (ou exporte no shell) antes de executar:

```bash
INTER_CLIENT_ID=seu_client_id
INTER_CLIENT_SECRET=seu_client_secret
INTER_PIX_KEY=sua_chave_pix
INTER_CERT_PATH=/caminho/para/certificado.p12
INTER_CERT_PASSWORD=senha_do_certificado # opcional se o certificado não tiver senha
INTER_API_BASE_URL=https://cdpj.partners.bancointer.com.br # ou sandbox, se aplicável
INTER_PIX_EXPIRATION=3600 # segundos de validade do QRCode
```

## Instalação
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Execução
Execute o servidor localmente com recarregamento automático:

```bash
uvicorn app.main:app --reload --port 8000
```

Acesse `http://localhost:8000` para gerar uma cobrança. O formulário cria a cobrança, exibe o QRCode retornado pela API do Inter e faz polling a cada 5s para atualizar o status (por exemplo `ATIVA` → `CONCLUIDA`).

## Observações
- Esta aplicação não configura webhooks; o acompanhamento é feito por consulta (`GET /pix/v2/cob/{txid}`).
- Certifique-se de apontar `INTER_API_BASE_URL` para o ambiente correto (produção ou sandbox) conforme a documentação oficial do Inter: https://developers.inter.co/references/pix.
