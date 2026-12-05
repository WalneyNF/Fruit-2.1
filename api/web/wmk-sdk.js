// WMK Engine SDK 2.0 - REST, mesmo origin por padrão.
export class WMKEngine {
  constructor({base="",token=""}={}) { this.base=base.replace(/\/$/,""); this.token=token; }
  async request(path,data,signal) {
    const r=await fetch(this.base+"/api/v1/"+path,{method:data===undefined?"GET":"POST",headers:{"Authorization":"Bearer "+this.token,"Content-Type":"application/json"},body:data===undefined?undefined:JSON.stringify(data),signal});
    const result=await r.json(); if(!r.ok) throw new Error(JSON.stringify(result.detail??result)); return result;
  }
  options(signal){return this.request("options",undefined,signal)}
  validate(position,signal){return this.request("validate-fen",position,signal)}
  analyze(position,signal){return this.request("analyze",position,signal)}
  bestMove(position,signal){return this.request("bestmove",position,signal)}
}
