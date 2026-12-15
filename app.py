import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

REGION = os.environ.get('AWS_REGION', 'ap-southeast-2')
API = os.environ.get('CAMPUS_API_URL', '')
HOST, PORT = '127.0.0.1', 8000
ORIGIN = f'http://{HOST}:{PORT}'
SESSION = boto3.Session(region_name=REGION)

PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Smart Campus Assistant</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#182638;font:15px system-ui,sans-serif}header{background:#12263f;color:white;padding:24px max(24px,calc((100vw - 1160px)/2));display:flex;align-items:center;justify-content:space-between;gap:20px}h1{font-size:24px;margin:0 0 5px}header p{margin:0;color:#b8cce4;font-size:13px}.brand{display:flex;gap:14px;align-items:center}.logo{background:#ffad53;color:#14263d;border-radius:12px;padding:12px;font-size:25px}.tag{border:1px solid #5b7290;border-radius:20px;padding:7px 12px;font-size:12px;white-space:nowrap}main{max-width:1200px;margin:auto;padding:28px 20px}h2{font-size:19px;margin:0 0 8px}p{line-height:1.5}.muted{color:#65748b;font-size:13px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:22px 0}.card,.stat{background:white;border:1px solid #dfe6ee;border-radius:13px;padding:20px;box-shadow:0 3px 12px #223a5510}.stat span{color:#65748b;font-size:13px}.stat strong{display:block;font-size:30px;margin-top:7px}.stat:nth-child(2){border-top:3px solid #eaa12c}.stat:nth-child(3){border-top:3px solid #2874d4}.stat:nth-child(4){border-top:3px solid #22a06b}.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px}label{display:block;font-weight:600;margin:14px 0 6px}input,textarea,select{font:inherit;border:1px solid #cbd6e3;border-radius:7px;padding:10px;background:white;color:#182638;width:100%}textarea{resize:vertical;min-height:84px}button{border:0;border-radius:7px;background:#235da8;color:white;font:600 14px system-ui;padding:10px 16px;cursor:pointer}button:hover{background:#194a8b}button:disabled{opacity:.55;cursor:wait}.secondary{color:#235da8;background:#eaf1fc}.secondary:hover{background:#dce8fa}.actions{display:flex;gap:8px;align-items:center;margin-top:14px;flex-wrap:wrap}.msg{white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0;color:#087346;font-size:13px}.err{color:#b42318}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;min-width:760px}th,td{text-align:left;padding:12px 8px;border-bottom:1px solid #e7edf4;vertical-align:top}th{color:#63748a;font-size:12px;background:#f7f9fc}td:nth-child(2){max-width:250px;overflow-wrap:anywhere}td select{min-width:115px;padding:6px;font-size:12px}.pill{display:inline-block;padding:4px 8px;border-radius:12px;background:#edf2f8;color:#43546b;font-size:12px;white-space:nowrap}.high{background:#fee4e2;color:#a32323}.pending{background:#fff3d4;color:#855a00}.progress{background:#e1edff;color:#1c58a5}.resolved{background:#d9f5e8;color:#087346}.headrow{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px}.ticket{font-family:monospace;font-size:11px;cursor:pointer;max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#235da8}.foot{margin-top:18px;color:#65748b;font-size:12px;text-align:center}#detail{overflow-wrap:anywhere} @media(max-width:700px){.cols{grid-template-columns:1fr}.stats{grid-template-columns:1fr 1fr}header{padding:18px}.tag{display:none}}
</style></head><body>
<header><div class="brand"><div class="logo">&#127891;</div><div><h1>Smart Campus Assistant</h1><p>Campus issue reporting &amp; resolution · ZEAL Institutes</p></div></div><div class="tag" id="connection">Checking AWS…</div></header>
<main><h2>Campus operations dashboard</h2><div class="muted">Authenticated local demonstration · AWS Sydney · Rule-based categorization</div>
<div class="stats"><div class="stat"><span>Total tickets loaded</span><strong id="total">—</strong></div><div class="stat"><span>Pending</span><strong id="pending">—</strong></div><div class="stat"><span>In progress</span><strong id="progress">—</strong></div><div class="stat"><span>Resolved</span><strong id="resolved">—</strong></div></div>
<div class="cols"><section class="card"><h2>Report a campus issue</h2><div class="muted">Category and priority are assigned automatically by Python.</div><form id="create"><label for="description">Complaint description</label><textarea id="description" required maxlength="1000" placeholder="Example: The classroom fan is not working."></textarea><label for="location">Location</label><input id="location" required maxlength="200" placeholder="Example: D Building, Room 204"><div class="actions"><button type="submit">Register complaint</button></div><p id="createMsg" class="msg" role="status"></p></form></section>
<section class="card"><h2>Track a ticket</h2><div class="muted">Retrieve a complaint directly from the AWS database.</div><form id="track"><label for="ticketId">Ticket ID</label><input id="ticketId" required placeholder="TKT-..."><div class="actions"><button type="submit">Find ticket</button></div></form><div id="detail" class="msg" role="status"></div></section></div>
<section class="card"><div class="headrow"><div><h2>Maintenance dashboard</h2><div class="muted">Demo operator view · click a ticket ID to track it.</div></div><button id="refresh" class="secondary">Refresh tickets</button></div><div id="listMsg" class="msg" role="status"></div><div class="tablewrap"><table><thead><tr><th>Ticket ID</th><th>Complaint</th><th>Location</th><th>Category</th><th>Priority</th><th>Status</th><th>Update status</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<div class="foot">Amazon API Gateway · IAM · AWS Lambda (Python) · DynamoDB · CloudWatch | Educational prototype; use fictional complaints only.</div></main>
<script>
const $=id=>document.getElementById(id);
function message(id,text,error=false){const el=$(id);el.textContent=text;el.className='msg'+(error?' err':'');}
async function call(data){const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});let result;try{result=await r.json()}catch{throw Error('Invalid API response ('+r.status+')')};if(!r.ok)throw Error(result.message||('HTTP '+r.status));return result;}
function cell(row,value,cls){let td=document.createElement('td');if(cls){let s=document.createElement('span');s.className=cls;s.textContent=value??'';td.append(s)}else td.textContent=value??'';row.append(td);return td;}
function statusClass(s){return ({'Pending':'pending','In Progress':'progress','Resolved':'resolved'})[s]||'';}
function render(tickets){$('rows').replaceChildren();$('total').textContent=tickets.length;$('pending').textContent=tickets.filter(t=>t.status==='Pending').length;$('progress').textContent=tickets.filter(t=>t.status==='In Progress').length;$('resolved').textContent=tickets.filter(t=>t.status==='Resolved').length;for(const t of tickets){let row=document.createElement('tr');let id=cell(row,t.ticket_id,'ticket');id.firstChild.title=t.ticket_id;id.firstChild.onclick=()=>{$('ticketId').value=t.ticket_id;$('track').requestSubmit()};cell(row,t.description);cell(row,t.location);cell(row,t.category);cell(row,t.priority,'pill '+(t.priority==='High'?'high':''));cell(row,t.status,'pill '+statusClass(t.status));let td=document.createElement('td'),sel=document.createElement('select');for(let s of ['Pending','In Progress','Resolved']){let o=document.createElement('option');o.value=s;o.textContent=s;o.selected=s===t.status;sel.append(o)}sel.onchange=async()=>{sel.disabled=true;try{await call({action:'update',ticket_id:t.ticket_id,status:sel.value});await load();message('listMsg','Ticket status updated.')}catch(e){message('listMsg',e.message,true);sel.value=t.status}finally{sel.disabled=false}};td.append(sel);row.append(td);$('rows').append(row)}}
async function load(){try{let result=await call({action:'list'});let tickets=result.tickets||[];tickets.sort((a,b)=>String(b.created_at).localeCompare(String(a.created_at)));render(tickets);$('connection').textContent='● AWS connected';message('listMsg',result.has_more?'Showing first page of tickets.':(tickets.length?'':'No tickets found.'));}catch(e){$('connection').textContent='AWS connection failed';message('listMsg',e.message,true);}}
$('refresh').onclick=load;
$('create').onsubmit=async e=>{e.preventDefault();let b=e.target.querySelector('button');b.disabled=true;message('createMsg','Submitting…');try{let r=await call({action:'create',description:$('description').value.trim(),location:$('location').value.trim()});let t=r.ticket;message('createMsg',`Registered successfully!\\n${t.ticket_id}\\n${t.category} · ${t.priority} · ${t.status}`);$('ticketId').value=t.ticket_id;e.target.reset();await load()}catch(e){message('createMsg',e.message,true)}finally{b.disabled=false}};
$('track').onsubmit=async e=>{e.preventDefault();let b=e.target.querySelector('button');b.disabled=true;message('detail','Searching…');try{let t=await call({action:'get',ticket_id:$('ticketId').value.trim()});message('detail',`${t.description}\\nLocation: ${t.location}\\nCategory: ${t.category}\\nPriority: ${t.priority}\\nStatus: ${t.status}`)}catch(e){message('detail',e.message,true)}finally{b.disabled=false}};
load();</script></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, data, content_type='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(data)

    def fail(self, status, message):
        self.send_data(status, json.dumps({'message':message}).encode())

    def valid_host(self):
        return self.headers.get('Host') == f'{HOST}:{PORT}'

    def do_GET(self):
        if not self.valid_host():
            return self.fail(403, 'Invalid host')
        if self.path != '/':
            return self.fail(404, 'Not found')
        self.send_data(200, PAGE.encode(), 'text/html')

    def do_POST(self):
        if not self.valid_host() or self.headers.get('Origin') != ORIGIN:
            return self.fail(403, 'Only requests from the local dashboard are allowed.')
        if self.path != '/api':
            return self.fail(404, 'Not found')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 16384 or self.headers.get_content_type() != 'application/json':
                return self.fail(400, 'Invalid request size or content type.')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or data.get('action') not in ('create','get','list','update'):
                return self.fail(400, 'Invalid action.')
            payload = json.dumps(data).encode()
            credentials = SESSION.get_credentials()
            if credentials is None:
                return self.fail(503, 'AWS login required. Run aws login --region ap-southeast-2.')
            req = AWSRequest(method='POST',url=API,data=payload,headers={'Content-Type':'application/json'})
            SigV4Auth(credentials.get_frozen_credentials(),'execute-api',REGION).add_auth(req)
            try:
                with urlopen(Request(API,data=payload,headers=dict(req.headers),method='POST'),timeout=20) as result:
                    self.send_data(result.status,result.read())
            except HTTPError as error:
                self.send_data(error.code,error.read())
        except (ValueError, TypeError):
            self.fail(400, 'Invalid JSON request.')
        except Exception as error:
            print('AWS request failed:', type(error).__name__)
            self.fail(502, 'AWS request failed. Check the CLI login, network and terminal output.')

if __name__ == '__main__':
    if not API:
        raise SystemExit('Set CAMPUS_API_URL to your deployed HTTPS /tickets endpoint first.')
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f'Smart Campus Assistant running at {ORIGIN}')
    print('Press Ctrl+C to stop. AWS credentials stay on your computer.')
    webbrowser.open(ORIGIN)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
