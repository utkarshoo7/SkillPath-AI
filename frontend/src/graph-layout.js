export function layout(topics){const rows={}; return topics.map(t=>{const i=rows[t.stage]||0;rows[t.stage]=i+1;return {id:t.id,x:i*245+30,y:(t.stage-1)*132+30};});}
export const statusOf=t=>t.status==='completed'?(t.gap==='known'?'known':'completed'):t.locked?'locked':t.status;
export const labels={known:'Already known',completed:'Completed',locked:'Locked',in_progress:'In progress',not_started:'Ready to learn'};
