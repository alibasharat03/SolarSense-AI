// Run against a dedicated, stopped n8n instance. Only the two project IDs are managed.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const env = process.env;
const api = new URL(env.SOLAR_API_URL || 'http://127.0.0.1:8000');
if (api.protocol !== 'https:' && !(api.protocol === 'http:' && ['api','localhost','127.0.0.1'].includes(api.hostname))) {
  throw Error('Remote API requires HTTPS');
}
for (const key of ['SOLAR_API_KEY','SOLAR_WEBHOOK_KEY','N8N_ENCRYPTION_KEY']) {
  if (!env[key] || env[key].length < 32) throw Error('Missing or short ' + key);
}
const credentials = [
  {id:'SolarSenseAPI001', name:'SolarSense API', type:'httpHeaderAuth',
   data:{name:'X-Solar-Key', value:env.SOLAR_API_KEY}},
  {id:'SolarSenseHook01', name:'SolarSense webhook', type:'httpHeaderAuth',
   data:{name:'X-Solar-Webhook', value:env.SOLAR_WEBHOOK_KEY}},
];
const workflows = ['Solar Plant User Analysis', 'Solar Plant AI Automation'].map(name => {
  const flow = JSON.parse(readFileSync(new URL('../automation/' + name + '.json', import.meta.url)));
  for (const node of flow.nodes) {
    if (node.type === 'n8n-nodes-base.httpRequest') {
      node.parameters.url = api.origin + new URL(node.parameters.url).pathname;
    }
  }
  return flow;
});
const temp = mkdtempSync(join(tmpdir(), 'solar-'));
function cli(...args) {
  execFileSync('n8n', args, {stdio:'inherit'});
}
try {
  for (const [type, payload] of [['credentials', credentials], ['workflow', workflows]]) {
    const path = join(temp, type + '.json');
    writeFileSync(path, JSON.stringify(payload), {mode:0o600});
    cli('import:' + type, '--input=' + path);
    rmSync(path);
  }
  cli('publish:workflow', '--id=' + workflows[0].id);
  if (env.SOLAR_MONITORING === 'true') cli('publish:workflow', '--id=' + workflows[1].id);
} finally {
  rmSync(temp, {recursive:true, force:true});
}
