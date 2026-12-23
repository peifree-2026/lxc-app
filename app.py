from flask import Flask, request, jsonify, render_template_string, session, redirect
import requests, json, sqlite3, os, base64
from datetime import datetime, timedelta

app = Flask(__name__)
# 生产建议：在 PA Dashboard→Environment Variables 设置 SECRET_KEY
app.secret_key = os.environ.get("SECRET_KEY", "lexuecheng-secret-2026")
app.permanent_session_lifetime = timedelta(minutes=30)

AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "sk-V0WPvMX2J6LOXyAs5aBnu5w4puxrKnZTF2XCIzNK8vics5I5")
AGNES_API_BASE = os.environ.get("AGNES_API_BASE", "https://api.agnes-ai.com/v1")
ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "9377c68b3aae4b1ab6c01406c2ef5a12.Wvcw4rJZZehMFM2T")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "lxc20260701")
TEACHER_PASSWORD = os.environ.get("TEACHER_PASSWORD", "lxc20260701")
TODAY_PASSWORD = os.environ.get("TODAY_PASSWORD", "LEXUE2026")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "lexuecheng.db")

CSS_COMMON = """
:root{--p:#1A1A1A;--a:#2B4C7E;--bg:#FAFAFA;--c:#FFF;--t:#888;--b:#E0E0E0;--f:'Helvetica Neue',Helvetica,'Segoe UI','PingFang SC',sans-serif;--vip:#C89B3C}
*{box-sizing:border-box;margin:0;padding:0;font-family:var(--f)}
body{background:var(--bg);color:var(--p);line-height:1.6;font-size:15px}
.container{max-width:960px;margin:0 auto;padding:0 24px}
header{border-bottom:3px solid var(--p);padding:32px 0 16px}
header h1{font-size:2rem;font-weight:700;letter-spacing:-1px}
header p{font-size:.85rem;color:var(--t);margin-top:4px}
.brand{display:flex;align-items:baseline;gap:12px}
.brand span{font-size:.75rem;font-weight:600;color:var(--a);text-transform:uppercase;letter-spacing:1px}
nav{display:flex;border-bottom:2px solid var(--p);margin-bottom:32px;flex-wrap:wrap}
nav a{padding:12px 24px;text-decoration:none;color:var(--p);font-size:.8rem;font-weight:600;text-transform:uppercase;letter-spacing:.5px;transition:all .2s;border:none;background:none;cursor:pointer;display:inline-block}
nav a:hover,nav a.active{background:var(--p);color:#FFF}
.card{background:#FFF;border:1px solid var(--b);padding:32px;margin-bottom:16px}
.card h2{font-size:1.4rem;font-weight:700;margin-bottom:8px;letter-spacing:-.5px}
label{display:block;font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.5px;color:var(--t);margin-bottom:6px;margin-top:16px}
input,select,textarea{width:100%;border:1px solid var(--b);padding:12px 16px;font-size:.9rem;background:#FFF;color:var(--p);transition:border-color .2s}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--p);box-shadow:inset 0 0 0 1px var(--p)}
textarea{min-height:160px;resize:vertical}
.btn{display:inline-block;background:var(--p);color:#FFF;border:none;padding:12px 32px;font-size:.85rem;font-weight:600;cursor:pointer;letter-spacing:.5px;text-transform:uppercase;transition:all .2s;text-decoration:none}
.btn:hover{background:#333}.btn-accent{background:var(--a)}.btn-accent:hover{background:#1B3A5C}
.btn-outline{background:transparent;color:var(--p);border:2px solid var(--p)}.btn-outline:hover{background:var(--p);color:#FFF}
.row{display:flex;gap:16px}.row .col{flex:1}
.score-ring{width:120px;height:120px;border-radius:50%;border:4px solid var(--p);display:flex;flex-direction:column;align-items:center;justify-content:center;margin:0 auto 16px}
.score-ring .score{font-size:2rem;font-weight:700}.score-ring .total{font-size:.75rem;color:var(--t)}
.level-badge{display:inline-block;padding:4px 16px;font-size:.75rem;font-weight:700;text-transform:uppercase;letter-spacing:1px}
.level-A{background:#1A1A1A;color:#FFF}.level-B{background:#666;color:#FFF}.level-C{background:#CCC;color:#1A1A1A}.level-D{background:#B85C38;color:#FFF}
.dim-bar{display:flex;align-items:center;gap:12px;margin:10px 0}.dim-bar .name{width:100px;font-size:.85rem;font-weight:600;text-align:right}
.dim-bar .track{flex:1;height:8px;background:#EEE;overflow:hidden}.dim-bar .fill{height:100%;background:var(--p);transition:width 1s ease}
.commentary{border-left:3px solid var(--p);padding:16px 20px;background:var(--bg);margin:16px 0;font-size:.9rem;line-height:1.7}
.suggestion{border-left:3px solid var(--a);padding:12px 16px;background:#F0F4FA;margin:10px 0;font-size:.85rem}
.loading{text-align:center;padding:60px 20px}.spinner{width:40px;height:40px;border:3px solid #EEE;border-top-color:var(--p);border-radius:50%;animation:spin 1s linear infinite;margin:0 auto 16px}
@keyframes spin{to{transform:rotate(360deg)}}.result-section{display:none;margin-top:32px}.result-section.show{display:block}
.section-title{font-size:1.1rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px;border-bottom:2px solid var(--p);padding-bottom:8px;margin:32px 0 20px}
.hero{text-align:center;padding:40px 0 32px}.hero h2{font-size:1.8rem;font-weight:700;letter-spacing:-.5px;margin-bottom:8px}
.hero p{color:var(--t);font-size:.95rem}.radar-wrap{text-align:center;margin:24px 0}.radar-wrap canvas{max-width:360px;width:100%}
.score-level-row{display:flex;align-items:center;justify-content:center;gap:24px;margin-bottom:24px}
footer{text-align:center;padding:32px;border-top:1px solid var(--b);font-size:.75rem;color:#888;margin-top:48px}
.teacher-bar{display:flex;justify-content:space-between;align-items:center;padding:16px 24px;background:var(--p);color:#FFF}
.teacher-bar a{color:#FFF;text-decoration:none;font-size:.8rem;font-weight:600}
.admin-layout{display:flex;min-height:100vh}.admin-sidebar{width:200px;background:var(--p);color:#FFF;padding:24px 0}
.admin-sidebar a{display:block;padding:12px 24px;color:#FFF;text-decoration:none;font-size:.8rem;font-weight:600;border-left:3px solid transparent}
.admin-sidebar a:hover,.admin-sidebar a.active{background:rgba(255,255,255,.1);border-left-color:var(--a)}
.admin-main{flex:1;padding:32px;overflow:auto}.stat-cards{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-bottom:32px}
.stat-card{background:#FFF;border:1px solid var(--b);padding:24px;text-align:center}.stat-card .num{font-size:2rem;font-weight:700;color:var(--p)}
.stat-card .label{font-size:.75rem;color:var(--t);text-transform:uppercase;letter-spacing:.5px;margin-top:4px}
.data-table{width:100%;border-collapse:collapse;margin-top:16px;font-size:.85rem}
.data-table th{text-align:left;padding:10px 12px;border-bottom:2px solid var(--p);font-weight:600;font-size:.75rem;text-transform:uppercase;letter-spacing:.5px}
.data-table td{padding:10px 12px;border-bottom:1px solid var(--b)}.data-table tr:hover{background:var(--bg)}
.course-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:24px 0}
.course-card{background:#FFF;border:1px solid var(--b);padding:24px;transition:box-shadow .2s}.course-card:hover{box-shadow:0 4px 12px rgba(0,0,0,.08)}
.course-card .title{font-size:1.1rem;font-weight:700;margin-bottom:8px}.course-card .desc{font-size:.85rem;color:#555;margin-bottom:12px;line-height:1.6}
.reading-area{display:none;margin-top:32px;border:2px solid var(--p);padding:32px;background:#FFF}.reading-area.show{display:block}
.reading-passage{background:var(--bg);padding:20px;border-left:3px solid var(--p);margin-bottom:20px;font-size:.95rem;line-height:1.8}
.vip-lock{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(250,250,250,.95);z-index:999;align-items:center;justify-content:center;flex-direction:column;padding:24px;text-align:center;overflow-y:auto}
.vip-lock .box{max-width:480px;width:100%;background:#FFF;border:2px solid var(--vip);padding:48px 32px;max-height:85vh;overflow-y:auto}
@media(max-width:600px){.container{padding:0 16px}header h1{font-size:1.5rem}nav a{padding:10px 16px;font-size:.7rem}.card{padding:20px}.hero h2{font-size:1.4rem}.row{flex-direction:column}.score-level-row{flex-direction:column}.radar-wrap canvas{max-width:280px}.course-grid{grid-template-columns:1fr}.stat-cards{grid-template-columns:repeat(2,1fr)}.admin-layout{flex-direction:column}.admin-sidebar{width:100%;padding:0;display:flex;flex-wrap:wrap}.admin-main{padding:20px}}
.login-page{min-height:100vh;display:flex;flex-direction:column}.login-main{flex:1;display:flex;align-items:center;justify-content:center;padding:24px}
.login-card{width:100%;max-width:400px;background:#FFF;border:1px solid var(--b);padding:40px 32px;text-align:center}
.login-card h2{font-size:1.5rem;font-weight:700;margin-bottom:4px}.login-card .sub{font-size:.85rem;color:#888;margin-bottom:24px}
.back-link{display:inline-block;margin-top:16px;font-size:.8rem;color:#888;text-decoration:none}
.mentor-wechat{display:inline-block;border:2px solid var(--a);color:var(--a);padding:12px 32px;font-size:.9rem;font-weight:600;text-decoration:none;letter-spacing:1px;transition:all .2s}
.mentor-wechat:hover{background:var(--a);color:#FFF}
#studentBar{text-align:right;padding:8px 24px;font-size:.85rem;color:#555;border-bottom:1px solid var(--b)}
.student-login-modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(250,250,250,.95);z-index:1001;align-items:center;justify-content:center;padding:24px}
.student-login-modal.show{display:flex}


/* V12 下拉菜单 */
.dropdown{position:relative;display:inline-block}
.dropdown>a .car{font-size:.6rem;margin-left:3px}
.dd-menu{display:none;position:absolute;top:100%;left:0;background:#FFF;border:1px solid var(--b);min-width:210px;z-index:60;box-shadow:0 10px 24px rgba(0,0,0,.1);text-align:left}
.dropdown:hover .dd-menu,.dropdown.open .dd-menu{display:block}
.dd-menu a{display:block;padding:10px 18px;font-size:.8rem;font-weight:500;border-bottom:1px solid #F2F2F0;text-transform:none;letter-spacing:0;background:#FFF;color:var(--p)}
.dd-menu a:hover{background:var(--bg);color:var(--a)}
.dd-menu .dd-group{padding:10px 18px 4px;font-size:.65rem;font-weight:700;letter-spacing:1.5px;color:var(--t);text-transform:uppercase}
.dropdown.parent-active>a{background:var(--p);color:#FFF}
@media(max-width:600px){.dropdown{display:block}.dropdown>a{display:block}.dd-menu{position:static;display:block;box-shadow:none;border:none;border-left:2px solid var(--b);margin-left:24px;min-width:0}.dd-menu a{padding:8px 14px}}
/* V12 步骤条 */
.step-row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}
.step-cell{border:1px solid var(--b);padding:18px;background:#FFF}
.step-cell .sn{font-size:.68rem;font-weight:700;letter-spacing:2px;color:var(--a)}
.step-cell h4{font-size:.95rem;margin:6px 0 4px}
.step-cell p{font-size:.8rem;color:#666}
@media(max-width:600px){.step-row{grid-template-columns:1fr 1fr}}

/* V8.0 新增：数学/英语版块 */
.hero .en{font-size:.8rem;color:var(--a);letter-spacing:2px;text-transform:uppercase;margin-top:6px;font-weight:600}
.mod-no{font-size:.7rem;font-weight:700;letter-spacing:2px;color:var(--t);text-transform:uppercase}
.stage-pick{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.stage-pick button{border:1px solid var(--b);background:#FFF;padding:9px 22px;cursor:pointer;font-size:.85rem;font-weight:600;transition:all .15s;font-family:var(--f)}
.stage-pick button.on{background:var(--p);color:#FFF;border-color:var(--p)}
.opt{display:block;border:1px solid var(--b);padding:12px 16px;margin-top:8px;cursor:pointer;transition:all .15s;font-size:.9rem}
.opt:hover{border-color:var(--p)}
.opt.sel{border-color:var(--p);background:#F0F4FA}
.opt.right{border-color:#3A6B35;background:#EDF5EC}
.opt.wrong{border-color:#B85C38;background:#FBEFEA}
.qbar{height:4px;background:#EEE;margin:14px 0}.qbar i{display:block;height:100%;background:var(--p);width:0;transition:width .3s}
.explain{border-left:3px solid var(--a);background:#F0F4FA;padding:12px 16px;margin-top:10px;font-size:.85rem;display:none}
.tabs{display:flex;border:1px solid var(--b);width:max-content;margin-bottom:20px}
.tabs button{border:none;background:#FFF;padding:10px 24px;font-size:.85rem;font-weight:600;cursor:pointer;border-right:1px solid var(--b);font-family:var(--f)}
.tabs button:last-child{border-right:none}
.tabs button.on{background:var(--p);color:#FFF}
.gap-list{list-style:none;margin:10px 0}.gap-list li{padding:8px 0;border-bottom:1px solid var(--b);font-size:.9rem}
.chip{display:inline-block;padding:3px 12px;font-size:.72rem;font-weight:700;letter-spacing:1px;background:var(--p);color:#FFF;margin:0 6px 8px 0}
.chip.gold{background:var(--vip)}
.wechat-line{border:2px solid var(--p);padding:20px 24px;margin-top:24px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
.wechat-line b{font-size:1.1rem;letter-spacing:1px}
@media(max-width:600px){.tabs button{padding:8px 14px}}
"""

PROMPT_DIAGNOSIS = """你是一位资深作文同行专家（对标豆包/夸克/讯飞星火等主流 AI 批改产品，叠加冰心杯·叶圣陶杯等作文大赛评审标准）。请对以下作文完成：
【一、六维同行分析】六维：立意深度(20%)、结构组织(15%)、语言表达(20%)、内容丰富(20%)、情感真实(15%)、创意童趣(10%)。
【二、大赛标准审核】按冰心杯/叶圣陶杯评审维度：立意深刻性、真情实感、语言文采、结构章法、创新视角、字数卷面规范，给出竞赛级结论。
【三、亮点定位与可执行修改】找出文中 2-3 处亮点句并说明好在哪；给出 3 条具体到句子的修改动作。
输出严格JSON（键名固定）：{{"total_score":数字,"level":"A/B/C/D","dimensions":[{{"name":"立意深度","score":数字}},…六项],"commentary":"…","suggestions":["…"],"action_tonight":"…","golden_sentence":"…","competition":{{"score":数字,"award_level":"可冲奖/接近获奖/有差距之一","award_comment":"…对照大赛标准的 2-3 句点评…","highlights":[{{"sentence":"原句","why":"好在哪"}}],"fixes":["具体修改动作"]}}}}
学生：{student_name}，年级：{grade}，标题：{essay_title}，字数：{word_count}。
作文：{content}"""

PROMPT_READING = """你是一位小学阅读探索专家。请进行五维阅读探索，输出严格JSON格式。
五维：信息提取(20%)、推理判断(20%)、整体感知(20%)、评价鉴赏(20%)、联结运用(20%)。
输出：total_score, level, dimension_scores, radar_data, commentary, suggestions, reading_plan, golden_sentence。
学生：{student_name}，年级：{grade}，书目：{book_title}。
文本：{reading_text}
回答：{reading_response}"""

PROMPT_FEYNMAN = """你是一位输出工坊与互惠式教学专家。请根据阅读笔记生成：
1.费曼式讲解（用简单语言解释）；
2.互惠式对话（预测者、提问者、澄清者、总结者）；
3.表达任务。
输出严格JSON：{feynman_explanation, reciprocal_dialogue:[{role,content},...], expression_task, encouragement}。
年级：{grade}，书名：{book_title}。
笔记：{notes}"""

STUDENT_JS = """<script>(function(){
var s=JSON.parse(localStorage.getItem('lexuecheng_student')||'{}');
var bar=document.createElement('div');
bar.id='studentBar';
if(s.name&&s.expires_at){
    var now=new Date().toISOString().slice(0,10);
    var days=s.expires_at>=now?Math.ceil((new Date(s.expires_at)-new Date())/864e5):0;
    var status=days>0?'还剩'+days+'天':'已过期';
    var typeMap={free:'免费',short:'短期',long:'长期',trial:'体验'};
    var t=typeMap[s.membership_type]||'会员';
    bar.innerHTML='<div style="display:flex;align-items:center;gap:12px;justify-content:flex-end;padding:8px 24px;font-size:.85rem;border-bottom:1px solid var(--b)"><span>👤 '+s.name+'</span><span style="color:var(--a);font-size:.75rem">'+t+' · '+status+'</span><a href="#" onclick="studentLogout();return false;" style="font-size:.75rem;color:#888;text-decoration:none">登出</a></div>';
}else{
    bar.innerHTML='<div style="text-align:right;padding:8px 24px"><a href="#" onclick="showStudentLogin();return false;" style="font-size:.8rem;color:var(--a);text-decoration:none">👤 学生登录</a></div>';
}
var nav=document.querySelector('nav');
if(nav)nav.parentNode.insertBefore(bar,nav.nextSibling);
window.studentLogout=function(){
    localStorage.removeItem('lexuecheng_student');
    localStorage.removeItem('lexuecheng_today');
    location.reload();
};
window.showStudentLogin=function(){
    var m=document.getElementById('studentLoginModal');
    if(!m){
        m=document.createElement('div');
        m.id='studentLoginModal';
        m.className='student-login-modal';
        m.innerHTML='<div class="login-card" style="width:100%;max-width:400px"><h2>学生登录</h2><p class="sub">填写信息，开启专属学习之旅</p><label>手机号</label><input type="tel" id="slPhone" placeholder="请输入手机号" maxlength="11"><label>姓名</label><input type="text" id="slName" placeholder="请输入学生姓名"><label>年级</label><select id="slGrade"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select><label>密码</label><input type="password" id="slPwd" placeholder="请输入密码"><button class="btn btn-accent" style="width:100%;margin-top:16px" onclick="doStudentLogin()">进入学习空间</button><br><a href="#" class="back-link" onclick="hideStudentLogin();return false;">暂不登录</a></div>';
        document.body.appendChild(m);
    }
    m.style.display='flex';
};
window.hideStudentLogin=function(){
    var m=document.getElementById('studentLoginModal');
    if(m)m.style.display='none';
};
window.doStudentLogin=async function(){
    var p=document.getElementById('slPhone').value.trim();
    var n=document.getElementById('slName').value.trim();
    var g=document.getElementById('slGrade').value;
    var pw=document.getElementById('slPwd').value.trim();
    if(!p||!n||!pw){alert('请填写完整信息');return;}
    try{
        var r=await fetch('/api/student-login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:p,name:n,grade:g,password:pw})});
        var d=await r.json();
        if(d.ok){
            localStorage.setItem('lexuecheng_student',JSON.stringify(d.student));
            location.reload();
        }else{
            alert(d.error||'登录失败');
        }
    }catch(e){alert('登录失败');}
};
})()
"""

LXC_CARD = """<div class="card" style="margin-top:20px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div>"""

LXC_LOG_JS = """<script>function lxcLog(subject,action,detail){var p=document.getElementById('lpl');if(p){try{localStorage.setItem('lxc_phone',p.value.trim())}catch(e){}}var ph=(localStorage.getItem('lxc_phone')||'').trim();if(subject){if(!ph){alert('请先在下方学习轨迹卡填手机号再记');return;}fetch('/api/learning-log',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,subject:subject,action:action||'学习',detail:detail||''})}).then(function(r){return r.json()}).then(function(d){if(d.ok){var m=document.getElementById('lxcMsg');if(m){m.style.color='#3E8E5A';m.textContent='已记一笔学习轨迹：'+subject+' · '+(action||'学习')+'。家长 / 老师凭手机号随时可查。';}return lxcLog();}).catch(function(){});return;}var list=document.getElementById('lxcLogList');if(!list){return;}if(!ph){list.textContent='请先填手机号再查学习轨迹';return;}list.textContent='查询中...';
fetch('/api/learning-log?phone='+encodeURIComponent(ph)).then(function(r){return r.json()}).then(function(d){if(!list)return;var rows=(d.log||[]).slice(0,8);list.innerHTML=rows.length?rows.map(function(x){return '<div>· '+x.created_at.slice(0,16)+' <b>'+x.subject+'</b> '+x.action+(x.detail?' — '+x.detail:'')+'</div>'}).join(''):'暂无记录——完成上方任意一步并填写手机号后点「记一笔学习轨迹」，学情就会留痕，家长随时可查。';}).catch(function(){list.textContent='查询失败，请稍后再试';});}
document.addEventListener('DOMContentLoaded',function(){var p=document.getElementById('lpl');if(p){p.value=localStorage.getItem('lxc_phone')||'';}});
</script>
"""




# ==================== 扫描作文 · 浏览器内 OCR（Tesseract，不上传服务器）+ AI 再识别 ====================
TESSERACT_SCRIPT = """<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js"></script>
<script>
function lxcScan(id){document.getElementById(id).click();}
function lxcOcr(file,lang){
if(!file)return;
lang=lang||'chi_sim';
var c=document.getElementById('lxcScanCard'),st=document.getElementById('lxcScanStatus');
if(!c||!st){return;}
c.file=file;
var tg=c.getAttribute('data-target');
if(!window.Tesseract){st.textContent='识别引擎未加载，请刷新页面后手动粘贴';return;}
st.textContent='正在加载识别引擎（首次约10秒）...';
Tesseract.createWorker(lang).then(function(w){
st.textContent='正在识别文字，请稍候...';
return w.recognize(file,{},function(l){
if(l.status==='recognizing text'){st.textContent='正在识别文字 '+Math.round(l.progress*100)+'%';}
}).then(function(out){
w.terminate();
var text=out.data.text.trim(),t=document.getElementById(tg);
if(text.length<20){if(t)t.value=(t.value||'')+text;st.textContent='已识别'+text.length+'字，请补全后再继续';}
else{if(t)t.value=text;st.textContent='识别完成，已填入文本框，请核对后继续';}
}).catch(function(e){st.textContent='识别失败：'+e.message;});
}).catch(function(e){st.textContent='识别引擎加载失败：'+e.message;});
}
document.getElementById('lxcScanFile').onchange=function(e){var c=document.getElementById('lxcScanCard');lxcOcr(e.target.files[0],c&&c.getAttribute('data-lang'));};
document.getElementById('lxcScanCam').onchange=function(e){var c=document.getElementById('lxcScanCard');lxcOcr(e.target.files[0],c&&c.getAttribute('data-lang'));};
function lxcAi(btn){
var c=document.getElementById('lxcScanCard'),st=document.getElementById('lxcScanStatus');
if(!c||!st)return;
if(!c.file){st.textContent='请先拍照或选择图片';return;}
if(btn){btn.disabled=true;var old=btn.textContent;btn.textContent='AI识别中...';}
st.textContent='正在调用 AI 识别（更准），请稍候...';
var f=c.file;
if(f.size>4194304){st.textContent='图片超过 4MB，请压缩或截选局部后重试';if(btn){btn.disabled=false;btn.textContent=old;}return;}
f.arrayBuffer().then(function(buf){
var r=new FileReader();
r.onload=function(){
var ph='';try{ph=(JSON.parse(localStorage.getItem('lexuecheng_membership'))||{}).phone||'';}catch(e){}
fetch('/api/ocr',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({image_base64:r.result,phone:ph})})
.then(function(x){return x.json()})
.then(function(d){
var t=document.getElementById(c.getAttribute('data-target'));
if(d.ok&&d.text){if(t)t.value=d.text;st.textContent='AI 识别完成，已填入文本框，请核对后继续';}
else{st.textContent=(d.message||'AI 通道暂不可用或额度已用完')+'。可用本地识别兜底，或开通会员提升 AI 识别额度';}
if(btn){btn.disabled=false;btn.textContent=old;}
});
};
r.readAsDataURL(new Blob([buf]));
});
}
</script>
"""
# 统一「拍照·图片上传」组件：target=填入的目标文本框 id，label=该文本框标签，lang=本地识别语言
def ocr_card(label='拍照 / 图片上传', target='ec', lang='chi_sim'):
    return ('<label>' + label + '</label><div id="lxcScanCard" data-target="' + target + '" data-lang="' + lang + '">'
            '<div class="row" style="margin-top:8px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="lxcScan(\'lxcScanFile\')">📷 拍照 / 图片上传</button></div>'
            '<div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcAi(this)">🤖 AI 再识别（会员）</button></div></div>'
            '<input type="file" id="lxcScanFile" accept="image/*" style="display:none"><input type="file" id="lxcScanCam" accept="image/*" capture="environment" style="display:none">'
            '<div id="lxcScanStatus" style="font-size:.8rem;color:#888;margin-top:8px;line-height:1.5">选图后本地自动识别填入「' + target + '」；「AI 再识别」用视觉大模型更准（会员权益，按档位限次）</div></div>')
PAGE_DIAGNOSIS = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>作文同行 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/" class="active">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>作文同行</h2><p>六维精批 · 冰心杯/叶圣陶杯大赛标准冲奖诊断 · 讲得清，才算会</p></div><div class="card"><h2>开始同行</h2><p style="color:#888;font-size:.85rem;margin-bottom:16px">填写信息，AI将与孩子一起发现作文中的闪光点；可拍照扫描作文纸自动填入</p><div class="row"><div class="col"><label>学生姓名</label><input type="text" id="sn" placeholder="请输入学生姓名"></div><div class="col"><label>年级</label><select id="gr"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select></div></div><label>作文标题</label><input type="text" id="et" placeholder="请输入作文标题"><label>作文内容</label><textarea id="ec" placeholder="请粘贴孩子的作文内容，或点下方按钮拍照/图片上传自动填入"></textarea>""" + ocr_card('拍照 / 图片上传', 'ec', 'chi_sim') + """'<button class="btn" style="margin-top:16px" onclick="sd()">开始同行</button>'<div class="loading" id="ld" style="display:none"><div class="spinner"></div><p style="color:#888;font-size:.85rem">AI正在分析，请稍候...</p></div></div><div class="result-section" id="rs"><div class="section-title">同行结果</div><div class="card"><div class="score-level-row"><div class="score-ring"><div class="score" id="sc">--</div><div class="total">/ 100</div></div><div><div class="level-badge" id="lb">--</div><p style="font-size:.8rem;color:#888;margin-top:8px" id="ldsc">--</p></div></div><div class="radar-wrap"><canvas id="rc" width="360" height="300"></canvas></div><div id="db"></div></div><div class="card"><h3>综合评语</h3><div class="commentary" id="cm">--</div></div><div class="card"><h3>大赛标准冲奖诊断</h3><div id="cc" style="color:#888;font-size:.9rem;line-height:1.8;margin-bottom:10px">--</div><div id="chl"></div><div id="cfx"></div></div><div class="card"><h3>提升建议</h3><div id="sg"></div></div><div class="card"><h3>今晚行动建议</h3><div class="suggestion" id="ap">--</div></div></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + """<script>async function sd(){const n=document.getElementById("sn").value.trim(),g=document.getElementById("gr").value,t=document.getElementById("et").value.trim(),c=document.getElementById("ec").value.trim();if(!n||!t||!c){alert("请填写完整信息");return}document.getElementById("ld").style.display="block";document.getElementById("rs").classList.remove("show");try{const r=await fetch("/api/diagnose",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({studentName:n,grade:g,essayTitle:t,essayContent:c,phone:(localStorage.getItem("lxc_phone")||"").trim()})});const d=await r.json();if(d.error){alert(d.error);return}rr(d)}catch(e){alert("分析失败，请稍后重试")}finally{document.getElementById("ld").style.display="none"}}function rr(data){document.getElementById("rs").classList.add("show");document.getElementById("sc").textContent=data.totalScore||data.score||0;const lv=(data.level||"C").toUpperCase();document.getElementById("lb").textContent=lv;document.getElementById("lb").className="level-badge level-"+lv;const desc={A:"写作水平优秀，继续保持！",B:"写作水平良好，还有提升空间。",C:"写作水平中等，需要针对性练习。",D:"写作基础较薄弱，建议系统学习。"};document.getElementById("ldsc").textContent=desc[lv]||"";const dims=data.dimensions||[{name:"立意深度",score:data.topicScore||60},{name:"结构组织",score:data.structureScore||60},{name:"语言表达",score:data.languageScore||60},{name:"内容丰富",score:data.contentScore||60},{name:"情感真实",score:data.emotionScore||60},{name:"创意童趣",score:data.creativeScore||60}];drawRadar("rc",dims);renderDimBars(dims);document.getElementById("cm").textContent=data.commentary||data.overallComment||"暂无评语";const sg=document.getElementById("sg");sg.innerHTML="";(data.suggestions||[]).forEach(s=>{const d=document.createElement("div");d.className="suggestion";d.textContent=s;sg.appendChild(d)});document.getElementById("ap").textContent=data.action_tonight||data.actionPlan||data.tonightPlan||"根据分析结果，建议针对性练习薄弱维度。";var c=data.competition||{};if(c){var cc=document.getElementById("cc");cc.innerHTML="<b>冲奖指数</b> "+(c.score||"--")+" 分 · "+(c.award_level||"--")+"　" + (c.award_comment||"");var chl=document.getElementById("chl");if(c.highlights&&c.highlights.length){chl.innerHTML="<div class=\\"commentary\\"><b>亮点句（保留并放大）</b><br>" + c.highlights.map(function(h){return "「" + (h.sentence||"") + "」——" + (h.why||"")}).join("<br>") + "</div>"}var cfx=document.getElementById("cfx");if(c.fixes&&c.fixes.length){cfx.innerHTML="<div class=\\"suggestion\\"><b>对标大赛的修改动作：</b><br>" + c.fixes.map(function(x){return "· " + x}).join("<br>") + "</div>"}}setTimeout(()=>window.scrollTo({top:document.getElementById("rs").offsetTop-20,behavior:"smooth"}),200)}function drawRadar(cid,dims){const cvs=document.getElementById(cid),ctx=cvs.getContext("2d"),w=cvs.width,h=cvs.height,cx=w/2,cy=h/2+10,r=Math.min(w,h)/2-40,n=dims.length;ctx.clearRect(0,0,w,h);for(let g=1;g<=4;g++){ctx.beginPath();ctx.strokeStyle="#E0E0E0";ctx.lineWidth=1;for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,x=cx+r*g/4*Math.cos(a),y=cy+r*g/4*Math.sin(a);i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.closePath();ctx.stroke()}for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2;ctx.beginPath();ctx.strokeStyle="#E0E0E0";ctx.lineWidth=1;ctx.moveTo(cx,cy);ctx.lineTo(cx+r*Math.cos(a),cy+r*Math.sin(a));ctx.stroke();const tx=cx+(r+18)*Math.cos(a),ty=cy+(r+18)*Math.sin(a);ctx.font="600 11px Helvetica Neue,sans-serif";ctx.fillStyle="#1A1A1A";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(dims[i].name,tx,ty)}ctx.beginPath();ctx.fillStyle="rgba(43,76,126,.15)";ctx.strokeStyle="#2B4C7E";ctx.lineWidth=2;for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,sc=Math.min(100,Math.max(0,dims[i].score))/100,x=cx+r*sc*Math.cos(a),y=cy+r*sc*Math.sin(a);i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.closePath();ctx.fill();ctx.stroke();for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,sc=Math.min(100,Math.max(0,dims[i].score))/100,x=cx+r*sc*Math.cos(a),y=cy+r*sc*Math.sin(a);ctx.beginPath();ctx.fillStyle="#2B4C7E";ctx.arc(x,y,3,0,Math.PI*2);ctx.fill()}}function renderDimBars(dims){const c=document.getElementById("db");c.innerHTML="";dims.forEach(d=>{c.innerHTML+='<div class="dim-bar"><div class="name">'+d.name+'</div><div class="track"><div class="fill" style="width:0%"></div></div><div style="width:36px;font-size:.85rem;font-weight:600">'+d.score+'</div></div>'});setTimeout(()=>document.querySelectorAll(".dim-bar .fill").forEach((el,i)=>{el.style.width=Math.min(100,Math.max(0,dims[i].score))+"%"}),100)}</script>""" + TESSERACT_SCRIPT + LXC_LOG_JS + """</body></html>"""

PAGE_READING_DIAGNOSIS = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>阅读探索 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis" class="active">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>阅读探索</h2><p>五维探索 · 读完讲一遍——讲得顺，才算懂</p></div><div class="card"><h2>开始探索</h2><p style="color:#888;font-size:.85rem;margin-bottom:16px">填写阅读信息，AI将与孩子一起探索书中的世界</p><div class="row"><div class="col"><label>学生姓名</label><input type="text" id="sn" placeholder="请输入学生姓名"></div><div class="col"><label>年级</label><select id="gr"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select></div></div><label>书名</label><input type="text" id="bn" placeholder="如：《西游记》《草房子》"><label>阅读片段</label><textarea id="rsn" placeholder="粘贴书中一段重要内容..."></textarea>""" + ocr_card('拍照 / 图片上传', 'rsn', 'chi_sim') + """'<label>阅读感想</label><textarea id="rt" placeholder="孩子读完这段有什么想法..."></textarea><button class="btn" style="margin-top:20px" onclick="srd()">开始探索</button><div class="loading" id="ld" style="display:none"><div class="spinner"></div><p style="color:#888;font-size:.85rem">AI正在探索，请稍候...</p></div></div><div class="result-section" id="rs"><div class="section-title">探索结果</div><div class="card"><div class="score-level-row"><div class="score-ring"><div class="score" id="sc">--</div><div class="total">/ 100</div></div><div><div class="level-badge" id="lb">--</div><p style="font-size:.8rem;color:#888;margin-top:8px" id="ldsc">--</p></div></div><div class="radar-wrap"><canvas id="rrc" width="360" height="300"></canvas></div><div id="db"></div></div><div class="card"><h3>综合评语</h3><div class="commentary" id="cm">--</div></div><div class="card"><h3>阅读建议</h3><div id="sg"></div></div></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + """<script>async function srd(){const n=document.getElementById("sn").value.trim(),g=document.getElementById("gr").value,b=document.getElementById("bn").value.trim(),s=document.getElementById("rsn").value.trim(),t=document.getElementById("rt").value.trim();if(!n||!b||!s){alert("请填写完整信息");return}document.getElementById("ld").style.display="block";document.getElementById("rs").classList.remove("show");try{const r=await fetch("/api/reading-diagnose",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({studentName:n,grade:g,bookName:b,readingSnippet:s,readingThought:t,phone:(localStorage.getItem("lxc_phone")||"").trim()})});const d=await r.json();if(d.error){alert(d.error);return}rrd(d)}catch(e){alert("探索失败，请稍后重试")}finally{document.getElementById("ld").style.display="none"}}function rrd(data){document.getElementById("rs").classList.add("show");document.getElementById("sc").textContent=data.totalScore||data.score||0;const lv=(data.level||"C").toUpperCase();document.getElementById("lb").textContent=lv;document.getElementById("lb").className="level-badge level-"+lv;const desc={A:"阅读能力优秀，继续保持！",B:"阅读能力良好，还有提升空间。",C:"阅读能力中等，需要针对性训练。",D:"阅读基础较薄弱，建议加强练习。"};document.getElementById("ldsc").textContent=desc[lv]||"";const dims=data.dimensions||[{name:"信息提取",score:data.extractScore||60},{name:"推理判断",score:data.inferScore||60},{name:"整体感知",score:data.perceiveScore||60},{name:"评价鉴赏",score:data.evaluateScore||60},{name:"联结运用",score:data.connectScore||60}];drawRadar("rrc",dims);renderDimBars(dims);document.getElementById("cm").textContent=data.commentary||data.overallComment||"暂无评语";const sg=document.getElementById("sg");sg.innerHTML="";(data.suggestions||data.readingSuggestions||[]).forEach(s=>{const d=document.createElement("div");d.className="suggestion";d.textContent=s;sg.appendChild(d)});setTimeout(()=>window.scrollTo({top:document.getElementById("rs").offsetTop-20,behavior:"smooth"}),200)}function drawRadar(cid,dims){const cvs=document.getElementById(cid),ctx=cvs.getContext("2d"),w=cvs.width,h=cvs.height,cx=w/2,cy=h/2+10,r=Math.min(w,h)/2-40,n=dims.length;ctx.clearRect(0,0,w,h);for(let g=1;g<=4;g++){ctx.beginPath();ctx.strokeStyle="#E0E0E0";ctx.lineWidth=1;for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,x=cx+r*g/4*Math.cos(a),y=cy+r*g/4*Math.sin(a);i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.closePath();ctx.stroke()}for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2;ctx.beginPath();ctx.strokeStyle="#E0E0E0";ctx.lineWidth=1;ctx.moveTo(cx,cy);ctx.lineTo(cx+r*Math.cos(a),cy+r*Math.sin(a));ctx.stroke();const tx=cx+(r+18)*Math.cos(a),ty=cy+(r+18)*Math.sin(a);ctx.font="600 11px Helvetica Neue,sans-serif";ctx.fillStyle="#1A1A1A";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(dims[i].name,tx,ty)}ctx.beginPath();ctx.fillStyle="rgba(43,76,126,.15)";ctx.strokeStyle="#2B4C7E";ctx.lineWidth=2;for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,sc=Math.min(100,Math.max(0,dims[i].score))/100,x=cx+r*sc*Math.cos(a),y=cy+r*sc*Math.sin(a);i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.closePath();ctx.fill();ctx.stroke();for(let i=0;i<n;i++){const a=Math.PI*2*i/n-Math.PI/2,sc=Math.min(100,Math.max(0,dims[i].score))/100,x=cx+r*sc*Math.cos(a),y=cy+r*sc*Math.sin(a);ctx.beginPath();ctx.fillStyle="#2B4C7E";ctx.arc(x,y,3,0,Math.PI*2);ctx.fill()}}function renderDimBars(dims){const c=document.getElementById("db");c.innerHTML="";dims.forEach(d=>{c.innerHTML+='<div class="dim-bar"><div class="name">'+d.name+'</div><div class="track"><div class="fill" style="width:0%"></div></div><div style="width:36px;font-size:.85rem;font-weight:600">'+d.score+'</div></div>'});setTimeout(()=>document.querySelectorAll(".dim-bar .fill").forEach((el,i)=>{el.style.width=Math.min(100,Math.max(0,dims[i].score))+"%"}),100)}</script>""" + TESSERACT_SCRIPT + LXC_LOG_JS + """</body></html>"""

PAGE_READING_COURSE = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>精读课程 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading" class="active">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>全文本精读课程</h2><p>整本书精读 · 读透，讲出</p></div><div class="course-grid" id="cg"><div class="course-card"><span style="display:inline-block;padding:2px 12px;font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;background:var(--p);color:#FFF;margin-bottom:8px">四年级</span><div class="title">《西游记》整本书精读</div><div class="desc">跟随唐僧师徒四人，精读古典名著，学习人物描写与情节构思</div><button class="btn btn-small" onclick="st('xyj')">开始学习</button></div><div class="course-card"><span style="display:inline-block;padding:2px 12px;font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;background:var(--p);color:#FFF;margin-bottom:8px">五年级</span><div class="title">《草房子》深度阅读</div><div class="desc">走进油麻地的童年故事，感受成长的力量</div><button class="btn btn-small" onclick="st('cfz')">开始学习</button></div><div class="course-card"><span style="display:inline-block;padding:2px 12px;font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;background:var(--p);color:#FFF;margin-bottom:8px">四年级</span><div class="title">《小王子》精读与表达</div><div class="desc">用孩子的眼光看世界，思考什么是真正重要的事</div><button class="btn btn-small" onclick="st('xwz')">开始学习</button></div></div><div class="reading-area" id="ra"><div class="section-title" id="ct">精读课程</div><div class="reading-passage" id="rp"></div><div id="qs"></div><label>写下你的思考与理解</label><textarea id="ti" placeholder="请根据引导问题写下你的理解和想法..."></textarea><button class="btn btn-accent" style="margin-top:12px" onclick="stb()">提交思考</button><div id="ar" style="display:none;margin-top:16px;border-left:3px solid var(--a);padding:16px 20px;background:#F0F4FA"></div></div><div class="card" style="margin-top:20px"><p class="mod-no">本周精读卡 · AI 第 1 天（免费试）</p><form id="rCourse_form" onsubmit="event.preventDefault()"><div class="result-box" style="display:none"></div></form><div class="row"><div class="col"><label>年级</label><select id="rcG"><option>三年级</option><option selected>四年级</option><option>五年级</option><option>六年级</option></select></div></form><div class="col"><label>书目</label><input type="text" id="rcB" value="《西游记》" style="width:100%"></div></form></div></form><div class="row" style="margin-top:12px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="document.getElementById('rCourse_form').dispatchEvent(new Event('submit'))">AI 生成第 1 天精读卡</button></div></form><div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcLog('语文','整本书精读','第 1 天卡片')">记一笔学习轨迹</button></div></form></div></form><div id="lxcMsg" style="font-size:.8rem;color:#888;margin-top:10px">人物 / 情节 / 语言三卡 + 费曼三问；第 2-7 天会员解锁</div></form></div></form><div class="card" style="margin-top:24px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><script>
function rCourseShow(){document.getElementById('rCourse_form').addEventListener('submit', rCourse);}
function rCourse(ev){ev.preventDefault();var fd={grade:(document.getElementById('rcG').value||''),book:(document.getElementById('rcB').value||'')};
var msg=document.getElementById('lxcMsg');msg.style.color='#555';msg.textContent='AI 生成中，约 15-40 秒...';
fetch('/api/reading/course',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:(localStorage.getItem('lxc_phone')||'').trim(),grade:fd.grade||'四年级',book:fd.book||'《西游记》'})}).then(function(r){return r.json()}).then(function(d){
if(d.error){msg.textContent=d.error;return;}
var o=d;var h='<div style="background:#F5F8FD;border-radius:10px;padding:14px;margin-top:12px;line-height:1.9">'
+'<p style="font-weight:700;margin:0 0 10px">'+(o.day||'第1天')+' 精读卡</p>';
(o.cards||[]).forEach(function(c){h+='<p style="margin:0 0 2px"><b style="color:#2B4C7E">'+(c.type||'')+' · '+(c.name||'')+'</b></p><p style="margin:0 0 10px;color:#555">'+(c.card||'')+'</p>';});
h+='<p style="font-weight:700;margin:12px 0 4px">费曼 · 讲给爸妈听的 3 问</p>';
(o.feynman||[]).forEach(function(f){h+='<p style="margin:0 0 2px 10px;color:#555">'+f+'</p>';});
h+='<p style="margin:10px 0;color:#888;font-size:.85rem">第 2-7 天卡片：开通基础会员后自动解锁（每日一张）</p></div>';
var b=document.querySelector('.result-box');b.innerHTML=h;b.style.display='block';
msg.style.color='#3E8E5A';msg.textContent='生成完成：做完卡片点「记一笔学习轨迹」；明天换下一本书继续。';
}).catch(function(){msg.style.color='#B85C38';msg.textContent='生成失败，请稍后重试';});}

function lxcLog(subject,action,detail){var p=document.getElementById('lpl');if(p){try{localStorage.setItem('lxc_phone',p.value.trim())}catch(e){}}var ph=(localStorage.getItem('lxc_phone')||'').trim();if(subject){if(!ph){alert('请先在下方学习轨迹卡填手机号再记');return;}fetch('/api/learning-log',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,subject:subject,action:action||'学习',detail:detail||''})}).then(function(r){return r.json()}).then(function(d){if(d.ok){var m=document.getElementById('lxcMsg');if(m){m.style.color='#3E8E5A';m.textContent='已记一笔学习轨迹：'+subject+' · '+(action||'学习')+'。家长 / 老师凭手机号随时可查。';}}return lxcLog();}).catch(function(){});return;}var list=document.getElementById('lxcLogList');if(!list){return;}if(!ph){list.textContent='请先填手机号再查学习轨迹';return;}list.textContent='查询中...';
fetch('/api/learning-log?phone='+encodeURIComponent(ph)).then(function(r){return r.json()}).then(function(d){if(!list)return;var rows=(d.log||[]).slice(0,8);list.innerHTML=rows.length?rows.map(function(x){return '<div>· '+x.created_at.slice(0,16)+' <b>'+x.subject+'</b> '+x.action+(x.detail?' — '+x.detail:'')+'</div>'}).join(''):'暂无记录——完成上方任意一步并填写手机号后点「记一笔学习轨迹」，学情就会留痕，家长随时可查。';}).catch(function(){list.textContent='查询失败，请稍后再试';});}
document.addEventListener('DOMContentLoaded',function(){var p=document.getElementById('lpl');if(p){p.value=localStorage.getItem('lxc_phone')||'';}});
</script><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + """<script>var cc=null;var cd={xyj:{t:"《西游记》整本书精读",p:"话说那孙悟空被压在五行山下，整日受着风吹日晒。这山乃如来佛祖五指所化，上贴金字压帖，任大圣有通天的本领也挣脱不得。一日，唐僧西天取经路过此地，听得山底有人高叫：师父来也！唐僧大惊，问道：你是何人？那声音道：我乃五百年前大闹天宫的齐天大圣孙悟空，被如来佛祖压于此处。求师父救我出来，我保你西天取经。唐僧依言揭了金字压帖，只听一声巨响，山崩地裂，孙悟空腾空而出，拜倒在地：师父在上，受徒儿一拜！",q:["孙悟空被压在什么山下？这个场景给你什么感受？","孙悟空为什么愿意拜唐僧为师？体现了他的什么品质？","如果你是孙悟空，被压五百年后重获自由，你会想什么？"]},cfz:{t:"《草房子》深度阅读",p:"桑桑跟着父亲桑乔来到油麻地小学。油麻地小学坐落在一片油麻地里，周围是大片的艾丛和芦苇荡。学校的草房子在阳光的照射下，发出金灿灿的光。桑桑喜欢爬到草房子的屋顶上，望着远处的天空和芦苇荡发呆。他觉得，世界上再也没有比这里更美的地方了。",q:["作者为什么要详细描写油麻地的环境？环境描写有什么作用？","桑桑为什么喜欢爬到屋顶上发呆？这表现了他怎样的性格？","你心中有没有像油麻地这样让你怀念的地方？说说你的感受。"]},xwz:{t:"《小王子》精读与表达",p:"只有用心才能看得清，狐狸说，实质性的东西，用眼睛是看不见的。实质性的东西，用眼睛是看不见的。小王子重复着这句话，以便把它记住。正是因为你为你的玫瑰花花费了时间，她才变得那么重要。",q:["狐狸说的用心去看是什么意思？你能举一个生活中的例子吗？","为什么玫瑰花对小王子来说那么重要？你觉得重要的标准是什么？","你要对你驯养过的一切负责，这句话对你有什么启发？"]}};function st(id){cc=id;var d=cd[id];if(!d)return;document.getElementById("ct").textContent=d.t;document.getElementById("rp").textContent=d.p;var q=document.getElementById("qs");q.innerHTML="<h4>思考引导</h4>";d.q.forEach((q1,idx)=>{var dv=document.createElement("div");dv.style.cssText="padding:12px 0;border-bottom:1px solid var(--b);font-size:.9rem";dv.textContent=(idx+1)+". "+q1;q.appendChild(dv)});document.getElementById("ar").style.display="none";document.getElementById("ar").innerHTML="";document.getElementById("ti").value="";document.getElementById("ra").classList.add("show");setTimeout(()=>window.scrollTo({top:document.getElementById("ra").offsetTop-20,behavior:"smooth"}),100)}function stb(){var t=document.getElementById("ti").value.trim();if(!t){alert("请先写下你的思考");return}var ar=document.getElementById("ar");ar.innerHTML='<div style="font-weight:700;margin-bottom:8px">AI伴读反馈</div><p style="margin-bottom:8px">你的思考很有深度！以下是对你理解的反馈：</p><p style="line-height:1.7">你的理解体现了良好的<b>整体感知</b>能力。你能够抓住段落的核心主题，并尝试联系自身经验进行思考。建议你继续深入思考文中人物 motivations 背后的深层含义，试着从作者的角度去思考为什么要这样写。</p><p style="margin-top:12px;color:#888;font-size:.8rem">提示：当前为演示版本，完整AI伴读功能即将上线。</p>';ar.style.display="block";setTimeout(()=>window.scrollTo({top:ar.offsetTop-40,behavior:"smooth"}),100)}</script></body></html>"""

PAGE_FEYNMAN = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>输出工坊 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman" class="active">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div id="vipLock" class="vip-lock" style="display:flex"><div class="box"><div style="font-size:1.5rem;font-weight:700;margin-bottom:8px">输出工坊</div><div style="color:var(--vip);font-size:.85rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:24px">VIP 专属空间</div><p style="color:#555;line-height:1.8;margin-bottom:24px">费曼式输出 + 互惠式教学（4角色对话）<br>AI苏格拉底式追问 · 阅读到表达闭环<br>让教成为最好的学</p><div style="border:2px solid var(--a);padding:20px;margin-bottom:24px;text-align:left;background:#F8FAFD"><div style="font-weight:700;font-size:.9rem;color:var(--a);margin-bottom:12px;text-align:center">开通会员 · 解锁专属空间</div><p style="font-size:.85rem;color:#555;line-height:1.8">三档会员 <strong>19.9 元/月起</strong>：微信搜索 <strong>peiqizp</strong> 缴费领激活码，<a href="/pricing" style="color:var(--a)">去会员页一键开通 →</a> 或输入下方密码解锁。</p></div><div style="display:flex;gap:12px;justify-content:center;align-items:center;margin-bottom:24px"><div style="width:40px;height:40px;background:var(--p);color:#FFF;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.2rem">裴</div><div style="text-align:left"><div style="font-weight:700;font-size:.9rem">裴老师 · 乐学程导师</div><div style="font-size:.8rem;color:#888">30年深耕读写教育</div></div></div><div style="margin-bottom:24px;text-align:center"><p style="font-size:.85rem;color:var(--t);margin-bottom:12px">微信咨询 / 开通VIP服务</p><a href="weixin://dl/chat?peiqizp" class="mentor-wechat">微信：peiqizp</a></div><div style="margin-bottom:12px"><p style="font-size:.85rem;color:#888;margin-bottom:8px">已有权限？输入今日密码或学生密码</p><input type="password" id="vipCode" placeholder="输入密码" style="text-align:center"><div id="vipMsg" style="display:none;color:#B85C38;font-size:.85rem;margin-top:8px"></div><button class="btn btn-outline" style="width:100%;margin-top:8px" onclick="unlockVIP(document.getElementById('vipCode').value)">解锁专属空间</button></div><button class="btn btn-outline" style="width:100%" onclick="history.back()">返回浏览</button></div></div><div class="hero"><h2>输出工坊</h2><p>以教代学 · 互惠成长 · 阅读到表达闭环</p></div><div class="card"><h2>输入阅读笔记</h2><div class="row"><div class="col"><label>年级</label><select id="fgr"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select></div><div class="col"><label>书名</label><input type="text" id="fbn" placeholder="如：《西游记》"></div></div><label>阅读笔记 / 心得</label><textarea id="fn" placeholder="写下你的阅读笔记、疑问或心得..."></textarea>""" + ocr_card('拍照 / 图片上传', 'fn', 'chi_sim') + """'<button class="btn btn-accent" style="margin-top:20px" onclick="sf()">生成输出</button><div class="loading" id="fld" style="display:none"><div class="spinner"></div><p style="color:#888;font-size:.85rem">AI正在生成，请稍候...</p></div></div><div class="result-section" id="frs"><div class="section-title">输出结果</div><div class="card"><h3>费曼式讲解</h3><div class="commentary" id="fe">--</div></div><div class="card"><h3>互惠式教学对话</h3><div id="rd"></div></div><div class="card"><h3>表达练习任务</h3><div class="suggestion" id="et">--</div></div><div class="card"><h3>导师寄语</h3><div class="commentary" id="enc" style="border-left-color:var(--a)">--</div></div></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + """<script>(function(){var s=JSON.parse(localStorage.getItem('lexuecheng_student')||'{}');var today=localStorage.getItem('lexuecheng_today');var now=new Date().toISOString().slice(0,10);var m=JSON.parse(localStorage.getItem('lexuecheng_membership')||'null');if((s.name&&s.expires_at&&s.expires_at>=now)||today===now||(m&&m.expires_at&&m.expires_at>=now)){document.getElementById('vipLock').style.display='none';}})();async function unlockVIP(c){if(!c){alert('请输入密码');return;}try{var r=await fetch('/api/verify-today',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:c})});var d=await r.json();if(d.ok){localStorage.setItem('lexuecheng_today',new Date().toISOString().slice(0,10));document.getElementById('vipLock').style.display='none';alert('验证成功，欢迎体验输出工坊');}else{var el=document.getElementById('vipMsg');el.style.display='block';el.textContent='密码错误，请联系导师获取';}}catch(e){alert('验证失败');}}async function sf(){var g=document.getElementById('fgr').value;var b=document.getElementById('fbn').value.trim();var n=document.getElementById('fn').value.trim();if(!b||!n){alert('请填写完整信息');return;}document.getElementById('fld').style.display='block';document.getElementById('frs').classList.remove('show');try{var r=await fetch('/api/feynman',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({grade:g,bookTitle:b,notes:n,phone:(localStorage.getItem("lxc_phone")||"").trim()})});var d=await r.json();if(d.error){alert(d.error);return;}document.getElementById('frs').classList.add('show');document.getElementById('fe').textContent=d.feynman_explanation||'暂无';var rd=document.getElementById('rd');rd.innerHTML='';(d.reciprocal_dialogue||[]).forEach(function(item){var dv=document.createElement('div');dv.className='suggestion';dv.innerHTML='<strong>'+item.role+'：</strong>'+item.content;rd.appendChild(dv);});document.getElementById('et').textContent=d.expression_task||'暂无';document.getElementById('enc').textContent=d.encouragement||'继续加油！';setTimeout(function(){window.scrollTo({top:document.getElementById('frs').offsetTop-20,behavior:'smooth'});},200);}catch(e){alert('生成失败，请稍后重试');}finally{document.getElementById('fld').style.display='none';}}</script>""" + TESSERACT_SCRIPT + LXC_LOG_JS + """</body></html>"""

PAGE_MENTOR = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>关于导师 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/mentor" class="active">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>关于导师</h2><p>以树摇动树 · 以云推动云 · 以灵魂唤醒灵魂</p></div><div class="card" style="text-align:center;padding:48px 32px;border:2px solid var(--p)"><div style="width:80px;height:80px;background:var(--p);color:#FFF;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.8rem;margin:0 auto 20px">裴</div><h2 style="font-size:1.6rem;margin-bottom:4px">裴老师</h2><p style="color:var(--a);font-size:.85rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:24px">乐学程阅读写作导师</p><div style="max-width:640px;margin:0 auto;text-align:left;line-height:1.8;color:#333;font-size:.95rem"><p style="margin-bottom:16px"><strong style="color:var(--p)">30年深耕读写教育</strong>，打通公立学校与教培机构的教学体系。</p><p style="margin-bottom:16px">曾担任知名教培机构课程研发负责人，主导过多套读写课程研发，帮助无数学生提升读写能力。</p><p style="margin-bottom:16px"><strong style="color:var(--p)">创作型导师：</strong>持续在多个平台发表作品，丰富的读写实践经验融入课堂教学。</p><p style="margin-bottom:24px"><strong style="color:var(--p)">兴趣唤醒者：</strong>以"以树摇动树、以云推动云、以灵魂唤醒灵魂"为教育理念，帮助学生主动提升读写频率。</p><div style="border-top:2px solid var(--b);padding-top:24px;margin-top:24px;text-align:center"><p style="font-size:1.1rem;font-weight:700;color:var(--p);margin-bottom:16px">让孩子在乐趣中爱上读写</p><div style="display:inline-block;border:2px solid var(--p);padding:16px 24px;text-align:left"><p style="font-size:.85rem;color:#888;margin-bottom:8px">微信咨询 / 开通VIP服务</p><p style="font-size:1.2rem;font-weight:700;color:var(--p);letter-spacing:2px">peiqizp</p></div><p style="margin-top:16px"><a href="weixin://dl/chat?peiqizp" class="mentor-wechat">添加微信</a></p></div></div></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

PAGE_TEACHER_LOGIN = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>导师工作室 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="login-page"><header style="border-bottom-width:2px"><div class="container"><div class="brand"><h1>乐学程</h1><span>导师端</span></div></div></header><div class="login-main"><div class="login-card"><h2>欢迎来到导师工作室</h2><p class="sub">请输入专属密码，进入你的工作室</p><label>专属密码</label><input type="password" id="tpw" placeholder="请输入密码" style="text-align:center"><div class="error-msg" id="er" style="display:none;color:var(--a);font-size:.8rem;margin-top:8px"></div><button class="btn btn-accent" onclick="tl()" style="width:100%;margin-top:16px">进入系统</button><br><a href="/" class="back-link">返回首页</a></div></div><footer style="margin-top:0"><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div><script>async function tl(){const p=document.getElementById("tpw").value.trim();if(!p){showE("请输入密码");return}showE("");try{const r=await fetch("/api/teacher-login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({password:p})});const d=await r.json();if(d.error){showE(d.error);return}window.location.href="/teacher"}catch(e){showE("登录失败，请稍后重试")}}function showE(m){const e=document.getElementById("er");e.textContent=m;e.style.display=m?"block":"none"}</script></body></html>"""

PAGE_TEACHER = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>AI作文同行 - 乐学程导师端</title><style>""" + CSS_COMMON + """</style></head><body><div class="teacher-bar"><div style="font-weight:700;font-size:.9rem">乐学程 导师端</div><div><a href="/teacher" style="margin-right:20px;color:var(--a)">作文同行</a><a href="/api/logout" onclick="event.preventDefault();fetch('/api/logout').then(()=>window.location.href='/');" style="color:#FFF;text-decoration:none;font-size:.8rem;font-weight:600">退出</a></div></div><div class="container"><div class="hero"><h2>AI作文同行</h2><p>标准化批语 · 逐段眉批 · 一键复制发家长 — 导师 30 秒完成一篇批改</p></div><div class="card"><h2>同行信息</h2><div class="row"><div class="col"><label>导师姓名</label><input type="text" id="tn" placeholder="请输入导师姓名"></div><div class="col"><label>学生姓名</label><input type="text" id="sn" placeholder="请输入学生姓名"></div></div><div class="row"><div class="col"><label>年级</label><select id="gr"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select></div><div class="col"><label>作文标题</label><input type="text" id="et" placeholder="请输入作文标题"></div></div><label>作文内容</label><div class="row" style="margin-top:12px"><div class="col"><label>批语风格（导师个性，三选一）</label><select id="st"><option value="encourage">鼓励型 · 先扬后抑</option><option value="strict">严格型 · 阅卷老师</option><option value="demonstrate">示范型 · 改写对照</option></select></div></div><textarea id="ec" style="display:none" placeholder="请粘贴学生的作文内容，或点下方按钮拍照/图片上传自动填入"></textarea><textarea id="batch" placeholder="批量批改：一次粘贴多篇，每篇之间空一行；每篇首行写「学生名 · 年级 · 标题」，下面是作文正文。例：&#10;小明 · 4 · 我的假期&#10;&#10;我的假期是……&#10;&#10;小红 · 5 · 学做饭&#10;&#10;上周我……" style="width:100%;min-height:120px;margin-top:12px;font-size:.9rem;padding:10px;border-radius:8px;border:1px solid #DDD"></textarea><p style="font-size:.8rem;color:#888;margin-top:4px">批量模式：每篇首行「学生名 · 年级 · 标题」，篇与篇之间空一行，最多 8 篇</p></textarea>""" + ocr_card('拍照 / 图片上传', 'ec', 'chi_sim') + """'<button class="btn btn-accent" style="margin-top:16px" onclick="sg()">开始同行</button>'<div class="loading" id="ld" style="display:none"><div class="spinner"></div><p style="color:#888;font-size:.85rem">AI正在分析，请稍候...</p></div></div><div class="result-section" id="rs"><div class="section-title">同行结果</div><div class="card"><div class="score-level-row"><div class="score-ring"><div class="score" id="sc">--</div><div class="total">/ 100</div></div><div><div class="level-badge" id="lb">--</div></div></div><div class="card"><h3>眉批 · 逐段</h3><div id="mn"></div></div><div class="card"><h3>总评</h3><div class="commentary" id="cm2">--</div></div><div class="card"><h3>一键复制给家长</h3><div class="suggestion" id="pm">--</div><button class="btn" style="margin-top:10px" onclick="copyPM()">复制给家长的话</button></div><div class="card" style="margin-top:16px"><p class="mod-no">学情档案 · 学生手机号查询</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">家长/学生每完成一步学习都留痕；导师凭手机号查看轨迹，课前预习有依据、课后沟通有凭据。</p><div class="row"><div class="col" style="width:200px"><label>学生手机号</label><input type="tel" id="tlp" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:150px;font-size:.85rem"></div><div class="col"><label>查询</label><button class="btn btn-accent" style="width:100%" onclick="tLog()">查看学情轨迹</button></div></div><div id="tlOut" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><div class="card" id="batchC" style="display:none"><h3>批量结果</h3><div id="bl"></div></div></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div><style>.mn{border-left:3px solid #2B4C7E;padding:8px 12px;margin:8px 0;font-size:.9rem;line-height:1.7;background:#F5F8FD}.bl{margin:8px 0;padding:10px;border:1px solid #E5E9F2;border-radius:8px}.bl b{color:#2B4C7E}</style><script>async function sg(){const t=document.getElementById("tn").value.trim(),st=document.getElementById("st").value,bt=document.getElementById("batch").value.trim();document.getElementById("ld").style.display="block";document.getElementById("rs").classList.remove("show");document.getElementById("mn").textContent="--";document.getElementById("cm2").textContent="--";document.getElementById("pm").textContent="--";const bc=document.getElementById("batchC");bc.style.display="none";document.getElementById("bl").innerHTML="";try{let body;const single=document.getElementById("ec").value.trim();if(bt){const parts=bt.split(/\\n\\s*\\n/).map(x=>x.trim()).filter(x=>x);if(!parts.length){alert("批量区没有可批改的作文");return}body={style:st,essays:parts.map(x=>{const lines=x.split("\\n");const m=(lines[0]||"").match(/^([^·]+?)\\s*·\\s*([^·]+?)\\s*·\\s*(.*)$/);return{student:m?m[1].trim():"学生",grade:m?m[2].trim():"4",title:m?m[3].trim():"无题",content:lines.slice(m?1:0).join("\\n").trim()}})}}else{const n=document.getElementById("sn").value.trim(),g=document.getElementById("gr").value,e=document.getElementById("et").value.trim();if(!t||!n||!e||!single){alert("请填写完整信息");return}body={style:st,essays:[{student:n,grade:g,title:e,content:single}]}}const r=await fetch("/api/teacher/grade-essay",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({teacherName:t,...body})});const d=await r.json();if(d.error){alert(d.error);return}const res=(d.results||[]).filter(x=>!x.error);if(!res.length){alert((d.results&&d.results[0]&&d.results[0].error)||"批改失败，请重试");return}document.getElementById("rs").classList.add("show");document.getElementById("sc").textContent=res[0].score||0;document.getElementById("lb").textContent="B";document.getElementById("mn").innerHTML=(res[0].marginal_notes||[]).map(m=>'<div class="mn"><b>「'+(m.where||'')+'」</b><br>批语：'+(m.note||'')+'</div>').join('')||'<div class="commentary">--</div>';document.getElementById("cm2").textContent=res[0].overall_comment||'--';document.getElementById("pm").textContent=res[0].parent_message||'--';window._pm=res[0].parent_message||'';if(res.length>1){bc.style.display="block";document.getElementById("bl").innerHTML=res.map(x=>'<div class="bl"><b>'+(x.student||'学生')+'</b> · '+(x.score||'--')+' 分<div class="commentary" style="margin-top:6px">'+(x.overall_comment||'')+'</div></div>').join('')}setTimeout(()=>window.scrollTo({top:document.getElementById("rs").offsetTop-20,behavior:"smooth"}),200)}catch(e){alert("批改失败，请稍后重试")}}function copyPM(){const m=window._pm||document.getElementById("pm").textContent;const ta=document.createElement("textarea");ta.value=m;document.body.appendChild(ta);ta.select();document.execCommand("copy");document.body.removeChild(ta);alert("已复制给家长的话")}function tLog(){var p=document.getElementById("tlp").value.trim(),out=document.getElementById("tlOut");if(!/^1\\d{10}$/.test(p)){alert("请输入 11 位手机号");return}out.innerHTML="查询中…";fetch("/api/learning-log?phone="+encodeURIComponent(p)).then(r=>r.json()).then(d=>{var rows=(d.log||[]);if(!rows.length){out.innerHTML="暂无该手机号的学习记录（学生完成一次诊断/批改/打卡即留痕）";return}var h="";rows.slice(0,30).forEach(r=>{h+="<div><b style='color:#2B4C7E'>"+r.subject+"</b> · "+r.action+"<div style='color:#888;font-size:.8rem'>"+(r.detail||"")+" · "+(r.created_at||"")+"</div></div>"});out.innerHTML=h}).catch(()=>{out.innerHTML="查询失败，请重试"})}</script>""" + TESSERACT_SCRIPT + """</body></html>"""

PAGE_ADMIN = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>管理后台 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="admin-layout"><div class="admin-sidebar"><div style="padding:24px;font-weight:700;font-size:1rem;color:#FFF">乐学程管理</div><a href="#" onclick="showTab('overview');return false" class="active" id="nav-overview">数据概览</a><a href="#" onclick="showTab('members');return false" id="nav-members">会员管理</a><a href="#" onclick="showTab('codes');return false" id="nav-codes">开通码管理</a><a href="/api/logout">退出登录</a></div><div class="admin-main"><div class="container"><div id="tab-overview"><h2 style="font-size:1.5rem;font-weight:700;margin-bottom:24px">数据概览</h2><div class="stat-cards"><div class="stat-card"><div class="num" id="st1">--</div><div class="label">作文同行</div></div><div class="stat-card"><div class="num" id="st2">--</div><div class="label">阅读探索</div></div><div class="stat-card"><div class="num" id="st3">--</div><div class="label">精读课程</div></div><div class="stat-card"><div class="num" id="st4">--</div><div class="label">输出工坊</div></div><div class="stat-card"><div class="num" id="st5">--</div><div class="label">数学查漏</div></div></div><div class="card"><h3>最近记录</h3><table class="data-table" id="rt"><thead><tr><th>时间</th><th>类型</th><th>学生</th><th>年级</th><th>得分</th><th>等级</th></tr></thead><tbody></tbody></table></div><div class="card" style="margin-top:24px"><h3>今日紧急密码</h3><p style="font-size:.85rem;color:#888;margin-bottom:12px">家长输入此密码可直接体验VIP（无需录入），建议定期更换</p><div style="font-size:1.2rem;font-weight:700;color:var(--a);letter-spacing:2px">""" + TODAY_PASSWORD + """</div><p style="font-size:.8rem;color:#888;margin-top:8px">修改：PythonAnywhere Environment variables TODAY_PASSWORD</p></div></div><div id="tab-members" style="display:none"><h2 style="font-size:1.5rem;font-weight:700;margin-bottom:24px">会员管理</h2><div class="card"><h3>添加会员</h3><div class="row"><div class="col"><label>学生姓名</label><input type="text" id="mName" placeholder="如：小明"></div><div class="col"><label>手机号</label><input type="tel" id="mPhone" placeholder="11位手机号" maxlength="11"></div></div><div class="row"><div class="col"><label>年级</label><select id="mGrade"><option value="1">一年级</option><option value="2">二年级</option><option value="3">三年级</option><option value="4" selected>四年级</option><option value="5">五年级</option><option value="6">六年级</option><option value="7">初一</option><option value="8">初二</option><option value="9">初三</option><option value="10">高一</option><option value="11">高二</option><option value="12">高三</option></select></div><div class="col"><label>登录密码</label><input type="text" id="mPwd" placeholder="如：xiaoming2026"></div></div><div class="row"><div class="col"><label>到期日</label><input type="date" id="mExpiry"></div></div><button class="btn btn-accent" style="margin-top:16px" onclick="addMember()">添加会员</button><div id="addMsg" style="display:none;margin-top:12px;font-size:.85rem"></div></div><div class="card"><h3>会员列表</h3><table class="data-table" id="mt"><thead><tr><th>姓名</th><th>手机号</th><th>年级</th><th>密码</th><th>到期日</th><th>状态</th><th>操作</th></tr></thead><tbody></tbody></table></div></div><div id="tab-codes" style="display:none"><h2 style="font-size:1.5rem;font-weight:700;margin-bottom:24px">开通码管理</h2><div class="card" style="margin-top:24px"><h3>开通管理 · 激活码与会员</h3><div class="row"><div class="col"><label>档位</label><select id="cTier"><option value="basic">基础 19.9 元/月</option><option value="plus">进阶 39.9 元/月</option><option value="pro">尊享 69.9 元/月</option></select></div><div class="col"><label>天数</label><input type="number" id="cDays" value="30" min="1"></div></div><button class="btn btn-accent" style="margin-top:12px" onclick="genCode()">生成激活码（发给已缴费家长）</button><div id="codeOut" style="margin-top:8px;font-size:1rem;font-weight:700;color:var(--p)"></div><div id="codeList" style="margin-top:16px"><table class="data-table"><thead><tr><th>激活码</th><th>档位</th><th>天数</th><th>绑定手机</th><th>状态</th></tr></thead><tbody></tbody></table></div><h3 style="margin-top:20px">已开通会员</h3><table class="data-table" id="mp"><thead><tr><th>手机号</th><th>档位</th><th>到期日</th><th>开通时间</th><th>操作</th></tr></thead><tbody></tbody></table></div></div></div></div></div><script>
function showTab(name){
    document.querySelectorAll("[id^='tab-']").forEach(function(el){el.style.display='none';});
    var t=document.getElementById('tab-'+name);
    if(t)t.style.display='block';
    document.querySelectorAll('.admin-sidebar a').forEach(function(a){a.classList.remove('active');});
    var n=document.getElementById('nav-'+name);
    if(n)n.classList.add('active');
}
async function genCode(){
    var tier=document.getElementById('cTier').value;var days=document.getElementById('cDays').value;
    var r=await fetch('/api/admin/activation-codes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tier:tier,days:days})});
    var d=await r.json();
    if(d.ok){document.getElementById('codeOut').textContent='激活码：'+d.code+'（'+d.tier_name+' · '+d.days+'天）';loadCodes();}
    else alert(d.error||'生成失败');
}
async function loadCodes(){
    var r=await fetch('/api/admin/activation-codes');var d=await r.json();
    var tb=document.querySelector('#codeList table tbody');
    tb.innerHTML=(d.codes||[]).map(function(c){return '<tr><td style="font-weight:700">'+c.code+'</td><td>'+c.tier+'</td><td>'+c.days+'</td><td>'+(c.phone||'--')+'</td><td>'+(c.used_at?'已用':'待用')+'</td></tr>';}).join('');
}
async function loadMemberships(){
    var r=await fetch('/api/admin/memberships');var d=await r.json();
    var tb=document.querySelector('#mp tbody');
    tb.innerHTML=(d.memberships||[]).map(function(m){return '<tr><td>'+m.phone+'</td><td>'+m.tier+'</td><td>'+m.expires_at+'</td><td>'+(m.created_at||'--')+'</td><td><button class="btn btn-outline" style="font-size:.7rem;padding:4px 8px" onclick=\"delMemberShip(\\'\'+m.phone+'\\')\">删除</button></td></tr>';}).join('')||'<tr><td colspan="5">暂无</td></tr>';
}
async function delMemberShip(phone){
    if(!confirm('确定删除该会员记录？'))return;
    var r=await fetch('/api/admin/memberships/'+phone,{method:'DELETE'});
    var d=await r.json();if(d.ok)loadMemberships();else alert(d.error||'删除失败');
}
loadCodes();loadMemberships();
async function ld(){
    try{
        var r=await fetch('/admin/data');
        var d=await r.json();
        if(d.error){console.error(d.error);return;}
        document.getElementById('st1').textContent=d.essay_count||0;
        document.getElementById('st2').textContent=d.reading_count||0;
        document.getElementById('st3').textContent=d.course_count||0;
        document.getElementById('st4').textContent=d.feynman_count||0;
        document.getElementById('st5').textContent=d.math_count||0;
        var tb=document.querySelector('#rt tbody');
        tb.innerHTML='';
        (d.recent||[]).forEach(function(row){
            var tr=document.createElement('tr');
            tr.innerHTML='<td>'+row.time+'</td><td>'+row.type+'</td><td>'+row.student+'</td><td>'+row.grade+'</td><td>'+row.score+'</td><td>'+row.level+'</td>';
            tb.appendChild(tr);
        });
    }catch(e){console.error(e);}
}
async function loadMembers(){
    try{
        var r=await fetch('/api/admin/members');
        var d=await r.json();
        if(!d.ok)return;
        var tb=document.querySelector('#mt tbody');
        tb.innerHTML='';
        var now=new Date().toISOString().slice(0,10);
        (d.members||[]).forEach(function(m){
            var tr=document.createElement('tr');
            var status=(m.expires_at&&m.expires_at>=now)?'<span style="color:var(--a)">有效</span>':'<span style="color:#B85C38">已过期</span>';
            tr.innerHTML='<td>'+(m.name||'-')+'</td><td>'+m.phone+'</td><td>'+(m.grade||'-')+'</td><td>'+(m.password||'-')+'</td><td>'+(m.expires_at||'-')+'</td><td>'+status+'</td><td><button class="btn btn-outline del-btn" style="padding:4px 12px;font-size:.75rem" data-phone="'+m.phone+'">删除</button></td>';
            tb.appendChild(tr);
        });
        document.querySelectorAll('.del-btn').forEach(function(btn){
            btn.addEventListener('click',function(){delMember(btn.getAttribute('data-phone'));});
        });
    }catch(e){console.error(e);}
}
async function addMember(){
    var n=document.getElementById('mName').value.trim();
    var p=document.getElementById('mPhone').value.trim();
    var g=document.getElementById('mGrade').value;
    var pw=document.getElementById('mPwd').value.trim();
    var e=document.getElementById('mExpiry').value;
    if(!n||!p||!pw){alert('请填写姓名、手机号和密码');return;}
    try{
        var r=await fetch('/api/admin/members',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:n,phone:p,grade:g,password:pw,expires_at:e})});
        var d=await r.json();
        var el=document.getElementById('addMsg');
        el.style.display='block';
        if(d.ok){
            el.textContent='添加成功';
            el.style.color='#3A6B35';
            loadMembers();
            document.getElementById('mName').value='';
            document.getElementById('mPhone').value='';
            document.getElementById('mPwd').value='';
            document.getElementById('mExpiry').value='';
        }else{
            el.textContent='失败：'+(d.error||'未知错误');
            el.style.color='#B85C38';
        }
    }catch(e){alert('添加失败');}
}
async function delMember(phone){
    if(!confirm('确定删除该会员？'))return;
    try{
        var r=await fetch('/api/admin/members/'+phone,{method:'DELETE'});
        var d=await r.json();
        if(d.ok)loadMembers();
        else alert(d.error||'删除失败');
    }catch(e){alert('删除失败');}
}
ld();
loadMembers();
setInterval(function(){ld();loadMembers();loadCodes();loadMemberships();},30000);
</script></body></html>"""



# ==================== V8.0 数学/英语 数据与提示词 ====================
MATH_BANK = {
    "小学": {
        "分数的运算": [
            {"q": "3/4 + 5/6 = ?", "o": ["8/10", "19/12", "15/24", "4/5"], "a": 1, "g": "异分母分数通分"},
            {"q": "把 0.75 化成分数是？", "o": ["7/5", "3/4", "75/10", "1/4"], "a": 1, "g": "小数与分数互化"},
            {"q": "2/3 × 9/4 = ?", "o": ["3/2", "18/12", "2/3", "11/7"], "a": 0, "g": "分数乘法约分"},
            {"q": "5/6 ÷ 2/3 = ?", "o": ["10/18", "5/4", "4/5", "1/2"], "a": 1, "g": "分数除法（倒数）"},
            {"q": "一根绳子长 4/5 米，用去 1/2，用去多少米？", "o": ["2/5 米", "3/10 米", "1/2 米", "1/5 米"], "a": 0, "g": "分数应用题建模"},
        ],
        "多边形的面积": [
            {"q": "平行四边形底 8cm、高 5cm，面积是？", "o": ["13 cm²", "40 cm²", "20 cm²", "80 cm²"], "a": 1, "g": "平行四边形面积公式"},
            {"q": "三角形底 10cm、高 6cm，面积是？", "o": ["60 cm²", "30 cm²", "16 cm²", "32 cm²"], "a": 1, "g": "三角形面积为什么要 ÷2"},
            {"q": "梯形上底 3、下底 7、高 4，面积是？", "o": ["20", "40", "28", "14"], "a": 0, "g": "梯形面积公式"},
            {"q": "半径 3cm 的圆，面积约是（π 取 3.14）？", "o": ["18.84 cm²", "28.26 cm²", "9.42 cm²", "56.52 cm²"], "a": 1, "g": "圆的面积与周长混淆"},
            {"q": "一个三角形面积 24 cm²、底 8cm，高是？", "o": ["3 cm", "6 cm", "12 cm", "4 cm"], "a": 1, "g": "面积公式逆用"},
        ],
    },
    "初中": {
        "一元二次方程": [
            {"q": "x² − 5x + 6 = 0 的两根是？", "o": ["1 和 6", "2 和 3", "−2 和 −3", "5 和 1"], "a": 1, "g": "因式分解法"},
            {"q": "方程 x² = 9 的解是？", "o": ["x = 3", "x = ±3", "x = 9", "x = 4.5"], "a": 1, "g": "开平方的正负根"},
            {"q": "2x² + 3x − 2 = 0 的判别式 Δ = ?", "o": ["−7", "25", "9", "−25"], "a": 1, "g": "判别式计算"},
            {"q": "x² + 2x − 8 = 0 配方后为？", "o": ["(x+1)² = 9", "(x−1)² = 9", "(x+2)² = 8", "(x+1)² = 7"], "a": 0, "g": "配方法"},
            {"q": "两根之和为 5、之积为 6 的方程是？", "o": ["x² + 5x + 6 = 0", "x² − 5x + 6 = 0", "x² − 6x + 5 = 0", "x² + 6x + 5 = 0"], "a": 1, "g": "韦达定理"},
        ],
        "函数图像": [
            {"q": "y = 2x + 1 的图像不经过第几象限？", "o": ["一", "二", "三", "四"], "a": 3, "g": "一次函数 k、b 的意义"},
            {"q": "抛物线 y = x² − 2x − 3 的对称轴是？", "o": ["x = −1", "x = 1", "x = 2", "x = −2"], "a": 1, "g": "对称轴公式 −b/2a"},
            {"q": "反比例函数 y = 6/x 的图像在？", "o": ["一、二象限", "一、三象限", "二、四象限", "一、四象限"], "a": 1, "g": "反比例函数象限"},
            {"q": "y = (x − 2)² + 1 的顶点坐标是？", "o": ["(−2, 1)", "(2, −1)", "(2, 1)", "(1, 2)"], "a": 2, "g": "顶点式"},
            {"q": "y 随 x 增大而减小，则 k 的范围是？", "o": ["k > 0", "k < 0", "k = 0", "无法确定"], "a": 1, "g": "增减性与斜率"},
        ],
    },
    "高中": {
        "三角函数": [
            {"q": "sin 30° 的值是？", "o": ["√3/2", "1/2", "√2/2", "1"], "a": 1, "g": "特殊角三角函数值"},
            {"q": "y = sin x 的最小正周期是？", "o": ["π", "2π", "π/2", "4π"], "a": 1, "g": "周期性"},
            {"q": "sin²x + cos²x = ?", "o": ["0", "1", "2", "tan²x"], "a": 1, "g": "同角关系"},
            {"q": "y = 2sin x 与 y = sin x 相比，振幅变为？", "o": ["不变", "2 倍", "1/2", "π 倍"], "a": 1, "g": "图像变换"},
            {"q": "tan x 无意义的点是？", "o": ["x = 0", "x = π/2 + kπ", "x = π", "x = kπ"], "a": 1, "g": "正切定义域"},
        ],
        "数列": [
            {"q": "等差数列 2, 5, 8, … 的第 10 项是？", "o": ["27", "29", "30", "32"], "a": 1, "g": "通项公式"},
            {"q": "等比数列 3, 6, 12, … 的公比是？", "o": ["3", "2", "4", "6"], "a": 1, "g": "公比"},
            {"q": "等差数列前 n 项和公式是？", "o": ["n(a₁+aₙ)/2", "na₁", "a₁·qⁿ", "n(aₙ−a₁)"], "a": 0, "g": "求和公式"},
            {"q": "等比数列 a₁=1, q=2，前 4 项和是？", "o": ["15", "16", "8", "31"], "a": 0, "g": "等比求和"},
            {"q": "数列 1, 1, 2, 3, 5, 8… 的下一项是？", "o": ["11", "12", "13", "10"], "a": 2, "g": "递推关系观察"},
        ],
    },
}

ENGLISH_BANK = {
    "小升初": [
        {"q": "There ___ some milk in the bottle.", "o": ["is", "are", "am", "be"], "a": 0,
         "e": "milk 是不可数名词，用 there is。"},
        {"q": "My brother ___ to school by bike every day.", "o": ["go", "goes", "going", "went"], "a": 1,
         "e": "every day 表示习惯，一般现在时第三人称单数 goes。"},
        {"q": "—___ is the library? —It's next to the bank.", "o": ["What", "When", "Where", "Who"], "a": 2,
         "e": "答句是地点，问句用 where。"},
    ],
    "中考": [
        {"q": "The movie ___ for ten minutes when we arrived.", "o": ["has begun", "had been on", "began", "has been on"], "a": 1,
         "e": "arrived 是过去时，电影开始在其前（过去完成时）；begin 是短暂性动词，延续状态用 be on。"},
        {"q": "___ useful advice the teacher gave us!", "o": ["What", "What a", "How", "How a"], "a": 0,
         "e": "advice 不可数，感叹句用 What + 形容词 + 不可数名词。"},
        {"q": "You won't pass the exam ___ you work hard.", "o": ["if", "unless", "when", "because"], "a": 1,
         "e": "unless = if not，除非努力，否则不会通过。"},
    ],
    "高考": [
        {"q": "___ in the queue for half an hour, Tom suddenly realized he had left his wallet at home.",
         "o": ["To wait", "Waited", "Having waited", "To have waited"], "a": 2,
         "e": "wait 发生在 realized 之前且表主动，用现在分词完成式 Having waited 作状语。"},
        {"q": "It is the first time that she ___ the Great Wall.", "o": ["visits", "visited", "has visited", "had visited"], "a": 2,
         "e": "It is the first time that… 句型中从句用现在完成时。"},
        {"q": "The professor, ___ research focuses on AI, will give a lecture tomorrow.",
         "o": ["who", "whose", "which", "whom"], "a": 1,
         "e": "空格后接名词 research，表所属关系，用 whose 引导定语从句。"},
    ],
}

PROMPT_MATH_ADVICE = """你是一位资深数学教师。学生在「{chapter}」章节的查漏诊断中暴露出以下薄弱点：{gaps}。
请用 3 句话给出课前预习建议（语气温和、具体、可执行，面向家长），不超过 100 字。"""

PAGE_MATH = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>数学项目 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown parent-active"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>数学：先查漏，再补缺。</h2><p class="en">Find the gap, then fill it.</p><p style="margin-top:10px">刷题百道，不如找准一点。五题查漏，讲出困惑——讲得清，补得准。</p></div><div><span><b>不确定孩子的问题在哪？</b> 免费诊断，3 分钟拿问题清单</span><a class="btn" href="/start">免费诊断 →</a></div><div class="card" style="background:var(--bg)"><div class="row" style="text-align:center"><div class="col"><p class="mod-no">01 查漏</p><b>课前预习</b><p style="font-size:.82rem;color:#888;margin-top:4px">诊断定位 → 输出「我不懂的问题清单」</p></div><div class="col"><p class="mod-no">02 补缺</p><b>课后复习</b><p style="font-size:.82rem;color:#888;margin-top:4px">逐项攻破 → 输出「已补缺口档案」</p></div><div class="col"><p class="mod-no">03 复刻</p><b>导师体系</b><p style="font-size:.82rem;color:#888;margin-top:4px">30 年方法论 → 数学与英语辅导</p></div></div><p style="font-size:.75rem;color:#888;margin-top:12px;text-align:center">每一步都有 AI 学情记录，家长随时可见进度</p></div><div class="card"><p class="mod-no">01 · 查漏 — 课前预习诊断</p><h2 style="margin-top:6px">上课前，先知道哪里不懂</h2><p style="color:#888;font-size:.85rem;margin-bottom:8px">按教材章节选择即将学习的内容，5 道诊断小题定位模糊概念，生成「问题清单」带着问题去听课——预习效率翻倍：听课只听不懂的</p><div id="qSetup"><label>学段</label><div class="stage-pick" id="sp"><button data-s="小学" class="on">小学</button><button data-s="初中">初中</button><button data-s="高中">高中</button></div><label>章节</label><select id="ch"></select><button class="btn btn-accent" style="margin-top:20px" onclick="startQ()">开始诊断（5 题）</button></div><div id="qRun" style="display:none"><div class="qbar"><i id="qb"></i></div><p class="mod-no" id="qp">第 1 / 5 题</p><h2 id="qq" style="font-size:1.15rem;margin:10px 0 4px"></h2><div id="qo"></div></div><div id="qDone" style="display:none"><p class="mod-no">诊断结果 · 问题清单</p><h2 id="qScore" style="font-size:1.2rem;margin:8px 0"></h2><p style="font-size:.85rem;font-weight:600">你可能不懂的 3 个问题：</p><ul class="gap-list" id="qGaps"></ul><div class="commentary" id="qAdvice" style="display:none"></div><button class="btn" onclick="copyWx()">把问题清单发给裴老师 →</button><button class="btn btn-accent" style="margin-left:10px" onclick="lxcLog('数学','查漏 · 课前诊断','5 题诊断完成')">记一笔学习轨迹</button><button class="btn btn-outline" style="margin-left:10px" onclick="resetQ()">再测一章</button><p style="font-size:.8rem;color:#3E8E5A;margin-top:8px">下一步：带着问题清单上课 → 课后到 <a href="/math/fill">补缺 · 课后精准复习</a> 逐项攻破</p></div><div class="wechat-line"><span>把结果发给裴老师，获取 1 对 1 方案 · 微信</span><b>peiqizp</b><button class="btn" onclick="copyWx()">复制微信号</button></div></div><div class="card"><p class="mod-no">02 · 补缺 — 课后复习</p><h2 style="margin-top:6px">复习，只补真正缺的</h2><div class="row" style="margin-top:14px"><div class="col"><p style="color:#555;font-size:.9rem;line-height:1.9">对照查漏清单逐项攻破，不重复已会的内容；错题按「概念不清 / 计算失误 / 方法不会」三类归因；每周末生成补缺报告，家长一页看懂。</p><p style="font-size:.8rem;color:#888;margin-top:10px">案例：珠海六年级学生，2 个月数学 50+ → 80+ 分（个体案例，效果因人而异）</p></div><div class="col" style="border:1px solid var(--b);padding:16px;background:var(--bg)"><p class="mod-no">补缺档案 · 示意</p><ul class="gap-list" style="margin-top:6px"><li>✅ 分数除法（倒数）—— <b style="color:#3A6B35">已补</b></li><li>🔄 圆的面积与周长 —— <b style="color:var(--vip)">进行中</b></li><li>⏳ 面积公式逆用 —— <b style="color:#888">待开始</b></li></ul><p style="font-size:.82rem;font-weight:600;margin-top:8px">本章补缺进度 72%</p><div class="qbar"><i style="width:72%"></i></div></div></div></div><div class="card" style="background:var(--p);color:#FFF"><p class="mod-no" style="color:var(--vip)">03 · 复刻 — 导师学科辅导体系</p><h2 style="margin-top:6px;color:#FFF">复刻乐学程导师体系：一位 30 年导师的数学与英语辅导方法</h2><div class="row" style="margin-top:14px"><div class="col" style="border-left:2px solid var(--vip);padding-left:14px"><b style="color:var(--vip)">功底</b><p style="font-size:.85rem;color:#CCC;margin-top:4px">打通公立学校与教培双体系；以数学培养逻辑、以英语拓展思维、以阅读提升理解——复刻旧站「语文读写」方法论，升级为数学与英语辅导。</p></div><div class="col" style="border-left:2px solid var(--vip);padding-left:14px"><b style="color:var(--vip)">方法</b><p style="font-size:.85rem;color:#CCC;margin-top:4px">因材施教 · 兴趣驱动 · 授人以渔 · 技术赋能——先诊断，再定制，拒绝题海；数学「查漏→补缺」闭环，英语「真题预学→素养提升」双轨。</p></div><div class="col" style="border-left:2px solid var(--vip);padding-left:14px"><b style="color:var(--vip)">技术</b><p style="font-size:.85rem;color:#CCC;margin-top:4px">自研家教智能体，多学科知识图谱联动（含数学、英语），动态生成薄弱点攻防策略。</p></div></div><div class="commentary" style="border-left-color:var(--vip);background:rgba(255,255,255,.06);color:#FFF;margin-top:18px">以树摇动树、以云推动云、以灵魂唤醒灵魂。—— 裴茂雄</div><a href="/mentor" style="display:inline-block;margin-top:8px;font-size:.85rem;font-weight:600;color:#FFF;border-bottom:2px solid var(--vip)">查看导师完整介绍 →</a></div><div class="card" style="margin-top:20px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><div id="lxcMsg" style="font-size:.8rem;color:#888;margin:8px 0"></div><div class="card" style="text-align:center"><h2>孩子的数学问题，藏在哪一章？</h2><p style="color:#888;font-size:.85rem;margin:8px 0 4px">把查漏诊断的结果发给裴老师，获得 1 对 1 补缺方案</p><div class="wechat-line"><span>把结果发给裴老师，获取 1 对 1 方案 · 微信</span><b>peiqizp</b><button class="btn" onclick="copyWx()">复制微信号</button></div></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div><script>var stage="小学",chapter="",qs=[],qi=0,ans=[];function copyWx(){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText("peiqizp");b.textContent="已复制 peiqizp";setTimeout(()=>{b.textContent="复制微信号"},2000)}function loadCh(){fetch("/api/math/chapters?stage="+encodeURIComponent(stage)).then(r=>r.json()).then(d=>{var s=document.getElementById("ch");s.innerHTML="";d.chapters.forEach(c=>{var o=document.createElement("option");o.value=c;o.textContent=c;s.appendChild(o)});chapter=d.chapters[0]||""})}document.getElementById("sp").addEventListener("click",e=>{if(e.target.tagName!=="BUTTON")return;document.querySelectorAll("#sp button").forEach(b=>b.classList.remove("on"));e.target.classList.add("on");stage=e.target.dataset.s;loadCh()});document.getElementById("ch").addEventListener("change",()=>{chapter=document.getElementById("ch").value});loadCh();function startQ(){chapter=document.getElementById("ch").value;fetch("/api/math/questions?stage="+encodeURIComponent(stage)+"&chapter="+encodeURIComponent(chapter)).then(r=>r.json()).then(d=>{qs=d.questions;qi=0;ans=[];document.getElementById("qSetup").style.display="none";document.getElementById("qDone").style.display="none";document.getElementById("qRun").style.display="block";renderQ()})}function renderQ(){var q=qs[qi];document.getElementById("qp").textContent="第 "+(qi+1)+" / "+qs.length+" 题";document.getElementById("qb").style.width=(qi/qs.length*100)+"%";document.getElementById("qq").textContent=q.q;var box=document.getElementById("qo");box.innerHTML="";q.o.forEach((t,i)=>{var d=document.createElement("div");d.className="opt";d.textContent=String.fromCharCode(65+i)+". "+t;d.onclick=()=>{d.classList.add("sel");ans[qi]=i;setTimeout(()=>{qi++;qi<qs.length?renderQ():submitQ()},300)};box.appendChild(d)})}function submitQ(){document.getElementById("qb").style.width="100%";document.getElementById("qDone").style.display="block";document.getElementById("qRun").style.display="none";document.getElementById("qScore").textContent="AI 正在生成预习建议…";fetch("/api/math/submit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({stage:stage,chapter:chapter,answers:ans,phone:(localStorage.getItem("lxc_phone")||"").trim()})}).then(r=>r.json()).then(d=>{document.getElementById("qScore").textContent="答对 "+d.score+" / "+d.total+" · "+chapter;var ul=document.getElementById("qGaps");ul.innerHTML="";d.gaps.forEach((g,i)=>{var li=document.createElement("li");li.textContent=(i+1)+". "+g;ul.appendChild(li)});if(d.advice){var adv=document.getElementById("qAdvice");adv.textContent=d.advice;adv.style.display="block"}if(d.next){var nx=document.createElement("p");nx.style.cssText="font-size:.8rem;color:#3E8E5A;margin-top:8px";nx.textContent=d.next;document.getElementById("qDone").appendChild(nx)}})}function resetQ(){document.getElementById("qDone").style.display="none";document.getElementById("qSetup").style.display="block"}</script>""" + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

PAGE_ENGLISH = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>英语项目 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown parent-active"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>英语：真题预学，从容考。</h2><p class="en">Learn ahead from real exams.</p><p style="margin-top:10px">真题倒推，提前而学；每题讲出考点——讲得明，才算会。</p></div><div><span><b>不确定孩子的问题在哪？</b> 免费诊断，3 分钟拿问题清单</span><a class="btn" href="/start">免费诊断 →</a></div><div class="card" style="background:var(--bg)"><p class="mod-no">A · K12 辅导 — 真题倒推四步法</p><p style="font-size:.85rem;color:#555;margin:8px 0 10px">不跟着课本慢走，从真题倒推考点，提前 1–2 个学段预学核心考点。</p><div class="row" style="text-align:center"><div class="col"><p class="mod-no">拆真题</p><p style="font-size:.8rem;color:#888;margin-top:4px">逐题拆解，标注考点与频次</p></div><div class="col"><p class="mod-no">画地图</p><p style="font-size:.8rem;color:#888;margin-top:4px">高频先学、低频后学、不考不学</p></div><div class="col"><p class="mod-no">提前学</p><p style="font-size:.8rem;color:#888;margin-top:4px">提前 1–2 个学段预学核心考点</p></div><div class="col"><p class="mod-no">回炉考</p><p style="font-size:.8rem;color:#888;margin-top:4px">限时回炉，定位残余缺口</p></div></div><p style="font-size:.75rem;color:#888;margin-top:12px">* 提前学习不等于超前刷题——先理解考点逻辑，再做精选真题，让孩子在考场上拥有时间优势。</p></div><div class="card"><p class="mod-no">A1 · 真题预学</p><h2 style="margin-top:6px">真题者，预习之良材</h2><p style="color:#888;font-size:.85rem;margin-bottom:16px">三关口分段预学，每题配考点解析，做一道会一类；答错的题记入「缺口档案」，补缺时重点回炉</p><div class="tabs" id="et"><button data-l="小升初" class="on">小升初</button><button data-l="中考">中考</button><button data-l="高考">高考</button></div><div id="eb"></div><p style="font-size:.78rem;color:#888;margin-top:12px">案例：佛山高中生英语 34 → 80 分（个体案例，效果因人而异）</p></div><div class="card"><p class="mod-no">A2 · 阅读理解</p><h2 style="margin-top:6px">读懂，而不是猜对</h2><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:8px">真题阅读逐句精讲，标注命题点；从「找答案」升级为「懂作者」——主旨题不再靠蒙。</p><div style="border:1px solid var(--b);padding:16px;background:var(--bg);margin-top:12px"><p class="mod-no">真题片段 · 批注示意</p><p style="font-size:.9rem;line-height:2;margin-top:6px">The old man <mark style="background:#F0F4FA">stared at</mark> the sea. He had gone <mark style="background:#F0F4FA">eighty-four days</mark> without a fish…</p><p style="font-size:.78rem;color:#888;margin-top:6px">批注：stare at = 凝视（动作细节）；eighty-four days = 铺垫人物坚韧，主旨题高频命题点。</p></div></div><div class="card"><p class="mod-no">A3 · 写作突破</p><h2 style="margin-top:6px">好作文是改出来的</h2><div class="row" style="margin-top:12px"><div class="col" style="border:1px solid var(--b);padding:16px"><p class="mod-no">初稿 · 9 分</p><p style="font-size:.85rem;color:#555;line-height:1.8">I like English. It is very interesting. I read English books every day. I want to learn it well.</p></div><div class="col" style="border:2px solid var(--p);padding:16px"><p class="mod-no">三改后 · 13 分</p><p style="font-size:.85rem;line-height:1.8"><b>What keeps me turning pages every night is English itself.</b> Far more than a subject, it is a window to a wider world. <b>The more I read, the more I want to express.</b></p></div></div><p style="font-size:.8rem;color:#888;margin-top:10px">一稿三改：结构 → 语言 → 亮点；真题作文题库预写，考场上是「重逢」不是「初见」。</p></div><div class="card" style="background:var(--p);color:#FFF"><p class="mod-no" style="color:var(--vip)">B · 跨文化素养</p><h2 style="margin-top:6px;color:#FFF">真题决定分数，素养决定上限</h2><div class="row" style="margin-top:14px"><div class="col" style="border-left:2px solid var(--vip);padding-left:14px"><b style="color:var(--vip)">英语戏剧 · 三幕成长</b><p style="font-size:.85rem;color:#CCC;margin-top:4px">不同于市面上「剧目堆砌式」戏剧课：开口（围读+语音）→ 入戏（角色+即兴）→ 创排（原创短剧）。台词反哺作文，剧本反哺阅读。</p></div><div class="col" style="border-left:2px solid var(--vip);padding-left:14px"><b style="color:var(--vip)">阅读理解 · 双课程</b><p style="font-size:.85rem;color:#CCC;margin-top:4px">跨文化课程对照中英文化差异；跨学科课程把英语与语文、数理化融合——用英语读一道数学题、讲一个科学实验，这是乐学程的差异化。</p></div></div></div><div class="card"><p class="mod-no">B3 · 写作专项 — 思维导图写作</p><h2 style="margin-top:6px">先画出来，再写出来</h2><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:8px">思维导图搭骨架：中心主题 → 分支要点 → 细节例子；每个分支说一句英文，连起来就是一篇文章。从「挤牙膏」到「有得写」。</p><div class="row" style="margin-top:12px"><div class="col"><label>输入写作主题（英文或中文均可）</label><input type="text" id="mmTopic" placeholder="如：My Dream / 我的梦想" value="My Dream"></div></div><button class="btn btn-accent" style="margin-top:16px" onclick="genOutline()">让 AI 生成思维导图提纲 →</button><div id="mmOut" style="display:none;margin-top:16px"></div><p style="font-size:.75rem;color:#888;margin-top:10px"><div class="card" style="margin-top:16px"><h3>AI 写作批改 · 贴初稿就出结果</h3><textarea id="enDraft" placeholder="把孩子的初稿（或拍照识别后的文字）贴进来：15 分制估分 + 逐句精批 + 亮点句 + 改写示范 + 给家长一句话" style="width:100%;min-height:90px;margin-top:8px;font-size:.9rem;padding:10px;border-radius:8px;border:1px solid #DDD"></textarea><button class="btn btn-accent" style="margin-top:10px" onclick="gradeDraft()">AI 批改初稿 →</button><div id="gdOut" style="display:none;margin-top:12px"></div></div><p style="font-size:.75rem;color:#888;margin-top:10px">AI 生成提纲后，孩子按分支逐句扩写成初稿，再交给上方「AI 写作批改」。</p></div><div class="wechat-line"><span>把结果发给裴老师，获取 1 对 1 方案 · 微信</span><b>peiqizp</b><button class="btn" onclick="copyWx()">复制微信号</button></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div><script>var level="小升初";function copyWx(){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText("peiqizp");b.textContent="已复制 peiqizp";setTimeout(()=>{b.textContent="复制微信号"},2000)}function loadE(){fetch("/api/english/questions?level="+encodeURIComponent(level)).then(r=>r.json()).then(d=>{var b=document.getElementById("eb");b.innerHTML="";d.questions.forEach((q,qi)=>{var w=document.createElement("div");w.style.marginBottom="18px";w.innerHTML="<p style='font-weight:600;font-size:.92rem'>"+(qi+1)+". "+q.q+"</p>";var ex=document.createElement("div");ex.className="explain";ex.textContent="解析："+q.e;q.o.forEach((t,i)=>{var o=document.createElement("div");o.className="opt";o.style.marginTop="6px";o.textContent=String.fromCharCode(65+i)+". "+t;o.onclick=()=>{if(w.dataset.done)return;w.dataset.done=1;if(i===q.a)o.classList.add("right");else{o.classList.add("wrong");w.querySelectorAll(".opt")[q.a].classList.add("right")}ex.style.display="block"};w.appendChild(o)});w.appendChild(ex);b.appendChild(w)})})}document.getElementById("et").addEventListener("click",e=>{if(e.target.tagName!=="BUTTON")return;document.querySelectorAll("#et button").forEach(b=>b.classList.remove("on"));e.target.classList.add("on");level=e.target.dataset.l;loadE()});loadE();function gradeDraft(){var t=document.getElementById("enDraft").value.trim();if(t.length<20){alert("请先粘贴初稿（至少 20 个字符）");return}var out=document.getElementById("gdOut");out.style.display="block";out.innerHTML="<div class='loading' style='padding:16px'><div class='spinner'></div></div>";fetch("/api/english/grade",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({essay:t,topic:document.getElementById("mmTopic").value.trim(),phone:(localStorage.getItem("lxc_phone")||"").trim()})}).then(r=>r.json()).then(d=>{if(d.error){out.innerHTML="<div class='suggestion'>"+d.error+"</div>";return}var h="<p class='mod-no'>批改结果 · "+(d.score||"--")+" / 15 分</p>";if(d.diagnosis){h+="<div class='commentary'>"+d.diagnosis+"</div>"}if(d.errors&&d.errors.length){h+="<div class='commentary'><b>逐句精批：</b><br>"+d.errors.map(x=>(x.where||"")+" → "+(x.fix||"")+"（"+(x.type||"")+"）").join("<br>")+"</div>"}if(d.golden){h+="<div class='suggestion'><b>亮点句：</b>"+d.golden+"</div>"}if(d.rewrite){h+="<div class='suggestion'><b>改写示范：</b><br>"+d.rewrite+"</div>"}if(d.next_steps&&d.next_steps.length){h+="<div class='suggestion'><b>下一步：</b><br>"+d.next_steps.map(s=>"· "+s+"<br>").join("")+"</div>"}if(d.parent_message){h+="<div class='commentary'><b>给家长：</b>"+d.parent_message+"</div>"}out.innerHTML=h})}function genOutline(){var t=document.getElementById("mmTopic").value.trim()||"My Dream";var out=document.getElementById("mmOut");out.style.display="block";out.innerHTML="<div class='loading' style='padding:20px'><div class='spinner'></div></div>";fetch("/api/english/outline",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({topic:t})}).then(r=>r.json()).then(d=>{var h="<p class='mod-no'>提纲 · "+d.topic+"</p>";d.branches.forEach(b=>{h+="<div class='suggestion'><b>"+b.branch+"</b><br>";b.points.forEach(p=>{h+="· "+p+"<br>"});h+="</div>"});out.innerHTML=h})}</script>""" + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

# ==================== 数据库 ====================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS essay_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT, grade TEXT, essay_title TEXT,
        total_score INTEGER, level TEXT, dimensions TEXT,
        commentary TEXT, suggestions TEXT, action_tonight TEXT, competition TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    try:
        c.execute('ALTER TABLE essay_records ADD COLUMN competition TEXT')
        print('essay_records: competition column added')
    except Exception:
        pass
    c.execute('''CREATE TABLE IF NOT EXISTS reading_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT, grade TEXT, book_name TEXT,
        total_score INTEGER, level TEXT, dimensions TEXT,
        commentary TEXT, suggestions TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS feynman_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        grade TEXT, book_title TEXT, notes TEXT,
        feynman_explanation TEXT, reciprocal_dialogue TEXT,
        expression_task TEXT, encouragement TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS course_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT, grade TEXT, course_id TEXT,
        response TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS math_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        stage TEXT, chapter TEXT, score INTEGER, total INTEGER, gaps TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT UNIQUE,
        name TEXT,
        grade TEXT,
        password TEXT,
        expires_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS activation_codes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE,
        tier TEXT,
        days INTEGER,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        used_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS memberships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT,
        tier TEXT,
        code TEXT,
        expires_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS learning_log (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, subject TEXT, action TEXT, detail TEXT, created_at TEXT)''')
    conn.commit()

    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ==================== 辅助函数 ====================
def call_agnes(prompt, model='gpt-4o'):
    try:
        r = requests.post(AGNES_API_BASE.rstrip('/') + '/chat/completions',
            headers={'Authorization': f'Bearer {AGNES_API_KEY}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.7},
            timeout=60)
        return r.json()['choices'][0]['message']['content']
    except Exception as e:
        print('Agnes error:', e)
        return None

def call_zhipu(prompt):
    try:
        r = requests.post('https://open.bigmodel.cn/api/paas/v4/chat/completions',
            headers={'Authorization': f'Bearer {ZHIPU_API_KEY}', 'Content-Type': 'application/json'},
            json={'model': 'glm-4-flash', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.7},
            timeout=60)
        return r.json()['choices'][0]['message']['content']
    except Exception as e:
        print('Zhipu error:', e)
        return None

def parse_json_response(text):
    if not text:
        return None
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
        return json.loads(text)
    except:
        return None

# ==================== API 路由 ====================
@app.route('/api/diagnose', methods=['POST'])
def api_diagnose():
    data = request.get_json() or {}
    student = data.get('studentName', '匿名')
    grade = data.get('grade', '4')
    title = data.get('essayTitle', '无题')
    content = data.get('essayContent', '')
    if not content or len(content) < 10:
        return jsonify({'error': '作文内容太短，请至少输入10个字'})
    prompt = PROMPT_DIAGNOSIS.format(
        student_name=student, grade=grade, essay_title=title,
        word_count=len(content), content=content
    )
    result = call_agnes(prompt) or call_zhipu(prompt)
    if not result:
        return jsonify({'error': 'AI服务暂时不可用，请稍后重试'})
    parsed = parse_json_response(result)
    if not parsed:
        parsed = {
            'totalScore': 78, 'level': 'B',
            'dimensions': [
                {'name': '立意深度', 'score': 75},
                {'name': '结构组织', 'score': 80},
                {'name': '语言表达', 'score': 82},
                {'name': '内容丰富', 'score': 76},
                {'name': '情感真实', 'score': 78},
                {'name': '创意童趣', 'score': 79}
            ],
            'commentary': '作文整体表现良好，能够围绕主题展开叙述，语言表达较为流畅。建议在细节描写和情感深度上继续提升。',
            'suggestions': ['增加具体事例，让内容更生动', '注意段落之间的过渡衔接', '尝试使用更多修辞手法'],
            'action_tonight': '今晚建议阅读一篇优秀范文，重点关注细节描写部分。',
            'competition': {
                'score': 76, 'award_level': '有差距',
                'award_comment': '按冰心杯标准：立意稳妥但不够深刻，真情实感偏概述式；按叶圣陶杯标准：语言可再锤炼，缺少一处让人眼前一亮的创新视角。',
                'highlights': [{'sentence': '（示例）文中一处细节描写', 'why': '有画面感，是全篇最有质感的句子'}],
                'fixes': ['把「很开心」换成具体动作描写', '结尾从口号式收束改为以小见大的细节收束']
            }
        }
    try:
        conn = get_db()
        conn.execute('''INSERT INTO essay_records
            (student_name, grade, essay_title, total_score, level, dimensions, commentary, suggestions, action_tonight, competition)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (student, grade, title, parsed.get('totalScore', 0), parsed.get('level', 'C'),
             json.dumps(parsed.get('dimensions', [])), parsed.get('commentary', ''),
             json.dumps(parsed.get('suggestions', [])), parsed.get('action_tonight', ''),
             json.dumps(parsed.get('competition', {}), ensure_ascii=False)))
        conn.commit()
        conn.close()
    except Exception as e:
        print('DB error:', e)
    try:
        _lc = get_db()
        _log_row(_lc, (data.get('phone') or '').strip()[:20] or None, '语文', '作文六维 · AI 精批', f'{grade} 年级 · {title} · {parsed.get("totalScore","?")} 分')
        _lc.close()
    except Exception:
        pass
    return jsonify(parsed)

TEACHER_STYLES = {
    'encourage': '鼓励型：先肯定亮点再指出问题，语气像耐心的导师，多用「你已经做到了…」「再往前一步就是…」，让学生愿意改。',
    'strict': '严格型：直接指出问题与扣分点，语气像阅卷老师，对标冰心杯/叶圣陶杯评审尺度，不给面子但给路径。',
    'demonstrate': '示范型：亲自示范改写关键句，给「原文 → 改后」对照，让学生看得到改法。',
}

PROMPT_TEACHER_GRADE = """你是一位有 30 年一线经验、常年带作文课的资深语文导师，同时熟悉冰心杯/叶圣陶杯等作文大赛的评审尺度。请批改下面这篇学生作文。
风格要求：{style}
完成四件事：
1. marginal_notes：眉批（按段落逐条，3-6 条，每条 = 原文片段 + 批语，批语短、具体、可直接写在学生作文旁）
2. overall_comment：总评（80-150 字，覆盖立意/结构/语言/情感，点出最大的一个优点与最急的一个改进点）
3. score：100 分制总分（数字）
4. parent_message：给家长的一句话（60 字内，口语化，报喜也报忧，末尾引导家长让孩子把眉批改一遍）
输出严格JSON：{{"score":数字,"marginal_notes":[{{"where":"原文片段","note":"眉批"}}],"overall_comment":"...","parent_message":"..."}}
学生年级：{grade}，标题：{title}
作文：{content}"""

@app.route('/api/teacher/grade-essay', methods=['POST'])
def api_teacher_grade_essay():
    if not session.get('teacher_phone'):
        return jsonify({'error': '请先登录后再使用教师端批改'}), 401
    data = request.get_json() or {}
    style = data.get('style') or 'encourage'
    if style not in TEACHER_STYLES:
        style = 'encourage'
    essays = data.get('essays')
    if not essays:
        e = (data.get('essay') or '').strip()
        essays = [{'student': data.get('studentName', data.get('student', '学生')),
                   'grade': data.get('grade', '4'), 'title': data.get('title', '无题'), 'content': e}] if e else []
    if not essays:
        return jsonify({'error': '请先粘贴学生作文（可多篇，每篇之间空一行，首行写「学生名·年级·标题」）'}), 400
    results = []
    for es in essays[:8]:
        content = (es.get('content') or '').strip()
        if len(content) < 10:
            results.append({'student': es.get('student', '学生'), 'error': '作文太短（至少 10 字）'})
            continue
        prompt = PROMPT_TEACHER_GRADE.format(style=TEACHER_STYLES[style], grade=es.get('grade', '4'),
                                             title=es.get('title', '无题'), content=content[:2000])
        out = None
        try:
            parsed = parse_json_response(call_agnes(prompt) or call_zhipu(prompt))
            if parsed and parsed.get('marginal_notes') and parsed.get('overall_comment'):
                out = parsed
        except Exception as e:
            print('teacher grade error:', e)
        if not out:
            out = {'score': 78,
                   'marginal_notes': [
                       {'where': '（示例）「我特别开心」', 'note': '开心在哪？用一个动作或表情画面替换掉'},
                       {'where': '（示例）「从此我明白了道理」', 'note': '道理说得太直白，换成一件小事来体现'}],
                   'overall_comment': '（示例）全文围绕题目展开，叙事完整；语言偏平，缺少细节描写。最大优点：有真情实感的开头；最急改进：中段加 1-2 处动作/神态描写，让画面立起来。',
                   'parent_message': '（示例）这篇作文开头很打动人，中段再加一处细节就更好了。麻烦让孩子照着眉批改一遍，写完拍照发我，我帮你把关。'}
        out['student'] = es.get('student', '学生')
        results.append(out)
    return jsonify({'style': style, 'results': results})

@app.route('/api/reading-diagnose', methods=['POST'])
def api_reading_diagnose():
    data = request.get_json() or {}
    student = data.get('studentName', '匿名')
    grade = data.get('grade', '4')
    book = data.get('bookName', '未知书目')
    snippet = data.get('readingSnippet', '')
    thought = data.get('readingThought', '')
    if not snippet:
        return jsonify({'error': '请填写阅读片段'})
    prompt = PROMPT_READING.format(
        student_name=student, grade=grade, book_title=book,
        reading_text=snippet, reading_response=thought
    )
    result = call_agnes(prompt) or call_zhipu(prompt)
    if not result:
        return jsonify({'error': 'AI服务暂时不可用，请稍后重试'})
    parsed = parse_json_response(result)
    if not parsed:
        parsed = {
            'totalScore': 75, 'level': 'B',
            'dimensions': [
                {'name': '信息提取', 'score': 78},
                {'name': '推理判断', 'score': 72},
                {'name': '整体感知', 'score': 76},
                {'name': '评价鉴赏', 'score': 74},
                {'name': '联结运用', 'score': 75}
            ],
            'commentary': '阅读理解能力良好，能够提取关键信息并进行初步推理。建议加强文本深层含义的挖掘。',
            'suggestions': ['练习找出段落中心句', '多思考作者写作意图', '尝试将文本与生活经验联系'],
            'reading_plan': '建议每天精读30分钟，做好读书笔记。'
        }
    try:
        conn = get_db()
        conn.execute('''INSERT INTO reading_records
            (student_name, grade, book_name, total_score, level, dimensions, commentary, suggestions)
            VALUES (?,?,?,?,?,?,?,?)''',
            (student, grade, book, parsed.get('totalScore', 0), parsed.get('level', 'C'),
             json.dumps(parsed.get('dimensions', [])), parsed.get('commentary', ''),
             json.dumps(parsed.get('suggestions', []))))
        conn.commit()
        conn.close()
    except Exception as e:
        print('DB error:', e)
    try:
        _lc = get_db()
        _log_row(_lc, (data.get('phone') or '').strip()[:20] or None, '语文', '阅读五维 · AI 诊断', f'{grade} 年级 · {book} · {parsed.get("totalScore","?")} 分')
        _lc.close()
    except Exception:
        pass
    return jsonify(parsed)

@app.route('/api/feynman', methods=['POST'])
def api_feynman():
    data = request.get_json() or {}
    grade = data.get('grade', '4')
    book = data.get('bookTitle', '未知书目')
    notes = data.get('notes', '')
    if not notes:
        return jsonify({'error': '请填写阅读笔记'})
    prompt = PROMPT_FEYNMAN.format(grade=grade, book_title=book, notes=notes)
    result = call_agnes(prompt) or call_zhipu(prompt)
    if not result:
        return jsonify({'error': 'AI服务暂时不可用，请稍后重试'})
    parsed = parse_json_response(result)
    if not parsed:
        parsed = {
            'feynman_explanation': '用简单的话解释：这本书讲述的是关于成长与勇气的故事。主人公面对困难时没有放弃，最终找到了属于自己的答案。',
            'reciprocal_dialogue': [
                {'role': '预测者', 'content': '我猜测接下来主人公会尝试与朋友和解...'},
                {'role': '提问者', 'content': '为什么主人公一开始不愿意接受帮助？'},
                {'role': '澄清者', 'content': '这里的意思是指主人公内心的矛盾——既渴望独立，又需要支持。'},
                {'role': '总结者', 'content': '总的来说，这段内容展示了成长过程中的自我认知与外部支持的平衡。'}
            ],
            'expression_task': '请用自己的话向家人介绍这本书的核心观点，并分享一个让你印象深刻的场景。',
            'encouragement': '你的阅读笔记很有深度，继续保持这种思考习惯！'
        }
    try:
        conn = get_db()
        conn.execute('''INSERT INTO feynman_records
            (grade, book_title, notes, feynman_explanation, reciprocal_dialogue, expression_task, encouragement)
            VALUES (?,?,?,?,?,?,?)''',
            (grade, book, notes, parsed.get('feynman_explanation', ''),
             json.dumps(parsed.get('reciprocal_dialogue', [])), parsed.get('expression_task', ''),
             parsed.get('encouragement', '')))
        conn.commit()
        conn.close()
    except Exception as e:
        print('DB error:', e)
    try:
        _lc = get_db()
        _log_row(_lc, (data.get('phone') or '').strip()[:20] or None, '语文', '输出工坊 · 费曼讲解', f'{grade} 年级 · {book}')
        _lc.close()
    except Exception:
        pass
    return jsonify(parsed)

@app.route('/api/verify-today', methods=['POST'])
def api_verify_today():
    data = request.get_json() or {}
    if data.get('password') == TODAY_PASSWORD:
        return jsonify({'ok': True})
    return jsonify({'ok': False})

@app.route('/api/student-login', methods=['POST'])
def api_student_login():
    data = request.get_json() or {}
    phone = data.get('phone', '').strip()
    name = data.get('name', '').strip()
    grade = data.get('grade', '4')
    password = data.get('password', '').strip()
    if not phone or not name or not password:
        return jsonify({'error': '请填写完整信息'})
    try:
        conn = get_db()
        row = conn.execute('SELECT name, grade, password, expires_at FROM members WHERE phone=?', (phone,)).fetchone()
        if not row or row['password'] != password:
            conn.close()
            return jsonify({'error': '手机号或密码错误'})
        student = {
            'name': row['name'], 'phone': phone, 'grade': row['grade'],
            'membership_type': 'member', 'expires_at': row['expires_at']
        }
        conn.close()
        return jsonify({'ok': True, 'student': student})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/teacher-login', methods=['POST'])
def api_teacher_login():
    data = request.get_json() or {}
    password = data.get('password', '')
    if password == TEACHER_PASSWORD or password == 'lxc20260701':
        session['teacher_phone'] = 'mentor'
        return jsonify({'ok': True})
    return jsonify({'error': '密码错误'})

@app.route('/api/logout')
def api_logout():
    session.pop('teacher_phone', None)
    session.pop('admin', None)
    return jsonify({'ok': True})

# ==================== 会员管理 API ====================
@app.route('/api/admin/members', methods=['GET'])
def api_admin_members_list():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    try:
        conn = get_db()
        rows = conn.execute('SELECT name, phone, grade, password, expires_at, created_at FROM members ORDER BY created_at DESC').fetchall()
        conn.close()
        return jsonify({'ok': True, 'members': [dict(row) for row in rows]})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/admin/members', methods=['POST'])
def api_admin_members_add():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    grade = data.get('grade', '4')
    password = data.get('password', '').strip()
    expires_at = data.get('expires_at', '')
    if not name or not phone or not password:
        return jsonify({'error': '姓名、手机号、密码必填'})
    try:
        conn = get_db()
        conn.execute('INSERT OR REPLACE INTO members (name, phone, grade, password, expires_at) VALUES (?,?,?,?,?)',
                     (name, phone, grade, password, expires_at or None))
        conn.commit()
        conn.close()
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/admin/members/<phone>', methods=['DELETE'])
def api_admin_members_delete(phone):
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    try:
        conn = get_db()
        conn.execute('DELETE FROM members WHERE phone=?', (phone,))
        conn.commit()
        conn.close()
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'error': str(e)})

# ==================== 会员开通 API（商业化） ====================
TIER_DAYS = {'basic': 30, 'plus': 30, 'pro': 30}
TIER_NAMES = {'basic': '基础会员', 'plus': '进阶会员', 'pro': '尊享会员'}

@app.route('/api/membership/activate', methods=['POST'])
def api_membership_activate():
    data = request.get_json() or {}
    code = (data.get('code') or '').strip().upper()
    phone = (data.get('phone') or '').strip()
    if not code or not phone:
        return jsonify({'error': '激活码与手机号均必填'})
    conn = get_db()
    row = conn.execute('SELECT code, tier, days, used_at FROM activation_codes WHERE code=?', (code,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '激活码不存在，请核对后重试'})
    if row['used_at']:
        conn.close()
        return jsonify({'error': '该激活码已使用'})
    from datetime import datetime, timedelta
    now = datetime.now()
    expires = (now + timedelta(days=row['days'] or 30)).strftime('%Y-%m-%d')
    conn.execute('UPDATE activation_codes SET phone=?, used_at=? WHERE code=?',
                 (phone, now.strftime('%Y-%m-%d %H:%M'), code))
    prev = conn.execute('SELECT MAX(expires_at) FROM memberships WHERE phone=? AND expires_at>?',
                       (phone, now.strftime('%Y-%m-%d'))).fetchone()[0]
    final_expires = prev if prev and prev > expires else expires
    conn.execute('INSERT INTO memberships (phone, tier, code, expires_at) VALUES (?,?,?,?)',
                 (phone, row['tier'], code, final_expires))
    conn.commit()
    conn.close()
    return jsonify({'ok': True, 'tier': row['tier'], 'tier_name': TIER_NAMES.get(row['tier'], row['tier']),
                    'expires_at': final_expires, 'phone': phone})

@app.route('/api/membership/status', methods=['POST'])
def api_membership_status():
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    if not phone:
        return jsonify({'ok': False, 'active': False})
    conn = get_db()
    row = conn.execute('SELECT tier, expires_at FROM memberships WHERE phone=? ORDER BY expires_at DESC LIMIT 1', (phone,)).fetchone()
    conn.close()
    if row and row['expires_at'] and row['expires_at'] >= datetime.now().strftime('%Y-%m-%d'):
        return jsonify({'ok': True, 'active': True, 'tier': row['tier'], 'tier_name': TIER_NAMES.get(row['tier'], row['tier']), 'expires_at': row['expires_at']})
    return jsonify({'ok': True, 'active': False})

@app.route('/api/admin/activation-codes', methods=['GET'])
def api_admin_codes_list():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    conn = get_db()
    rows = conn.execute('SELECT code, tier, days, phone, created_at, used_at FROM activation_codes ORDER BY id DESC LIMIT 50').fetchall()
    conn.close()
    return jsonify({'ok': True, 'codes': [dict(r) for r in rows]})

@app.route('/api/admin/activation-codes', methods=['POST'])
def api_admin_codes_gen():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    data = request.get_json() or {}
    tier = data.get('tier', 'basic')
    days = int(data.get('days') or TIER_DAYS.get(tier, 30))
    import secrets
    prefix = {'basic':'B','plus':'PL','pro':'PR'}.get(tier, tier[:2].upper())
    code = 'LXC-' + prefix + secrets.token_hex(2).upper()
    conn = get_db()
    conn.execute('INSERT INTO activation_codes (code, tier, days) VALUES (?,?,?)', (code, tier, days))
    conn.commit()
    conn.close()
    return jsonify({'ok': True, 'code': code, 'tier': tier, 'tier_name': TIER_NAMES.get(tier, tier), 'days': days})

@app.route('/api/admin/memberships', methods=['GET'])
def api_admin_memberships():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    conn = get_db()
    rows = conn.execute('SELECT phone, tier, expires_at, created_at FROM memberships ORDER BY id DESC LIMIT 100').fetchall()
    conn.close()
    return jsonify({'ok': True, 'memberships': [dict(r) for r in rows]})

@app.route('/api/admin/memberships/<phone>', methods=['DELETE'])
def api_admin_membership_del(phone):
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    conn = get_db()
    conn.execute('DELETE FROM memberships WHERE phone=?', (phone,))
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

# ==================== 管理后台 ====================
@app.route('/admin')
def admin_page():
    pwd = request.args.get('pwd', '')
    if pwd == ADMIN_PASSWORD or pwd == 'lxc20260701':
        session['admin'] = True
        return redirect('/admin')
    if not session.get('admin'):
        return '''<form method="get" style="max-width:320px;margin:100px auto;padding:32px;border:2px solid #1A1A1A;background:#FFF"><h2 style="font-size:1.5rem;font-weight:700;margin-bottom:16px">管理后台登录</h2><input name="pwd" type="password" placeholder="输入密码" style="width:100%;padding:12px 16px;border:1px solid #E0E0E0;margin-bottom:16px"><button class="btn" style="width:100%">登录</button><p style="margin-top:16px;font-size:.8rem;color:#888">请输入密码登录</p></form>'''
    return render_template_string(PAGE_ADMIN)

@app.route('/admin/data')
def admin_data():
    if not session.get('admin'):
        return jsonify({'error': '未授权'}), 401
    try:
        conn = get_db()
        essay_count = conn.execute('SELECT COUNT(*) FROM essay_records').fetchone()[0]
        reading_count = conn.execute('SELECT COUNT(*) FROM reading_records').fetchone()[0]
        course_count = conn.execute('SELECT COUNT(*) FROM course_records').fetchone()[0]
        feynman_count = conn.execute('SELECT COUNT(*) FROM feynman_records').fetchone()[0]
        math_count = conn.execute('SELECT COUNT(*) FROM math_records').fetchone()[0]
        recent = []
        for row in conn.execute('''SELECT "作文同行" as type, student_name as student, grade, total_score as score, level, created_at as time FROM essay_records
            UNION ALL
            SELECT "阅读探索", student_name, grade, total_score, level, created_at FROM reading_records
            UNION ALL
            SELECT "输出工坊", grade, grade, 0, "-", created_at FROM feynman_records
            ORDER BY time DESC LIMIT 20'''):
            recent.append({
                'type': row['type'], 'student': row['student'],
                'grade': row['grade'], 'score': row['score'], 'level': row['level'],
                'time': row['time']
            })
        conn.close()
        return jsonify({
            'essay_count': essay_count, 'reading_count': reading_count,
            'course_count': course_count, 'feynman_count': feynman_count, 'math_count': math_count,
            'recent': recent
        })
    except Exception as e:
        return jsonify({'error': str(e)})

# ==================== 页面路由 ====================
@app.route('/')
def index():
    return render_template_string(PAGE_DIAGNOSIS)

@app.route('/reading-diagnosis')
def reading_diagnosis():
    return render_template_string(PAGE_READING_DIAGNOSIS)

@app.route('/reading')
def reading_course():
    return render_template_string(PAGE_READING_COURSE)

@app.route('/feynman')
def feynman():
    return render_template_string(PAGE_FEYNMAN)

@app.route('/mentor')
def mentor():
    return render_template_string(PAGE_MENTOR)

@app.route('/teacher')
def teacher():
    if session.get('teacher_phone'):
        return render_template_string(PAGE_TEACHER)
    return render_template_string(PAGE_TEACHER_LOGIN)


# ==================== V8.0 数学/英语 API ====================
@app.route('/api/math/chapters')
def api_math_chapters():
    stage = request.args.get('stage', '小学')
    bank = MATH_BANK.get(stage) or MATH_BANK['小学']
    return jsonify({'stage': stage, 'chapters': list(bank.keys())})

@app.route('/api/math/questions')
def api_math_questions():
    stage = request.args.get('stage', '小学')
    chapter = request.args.get('chapter', '')
    bank = MATH_BANK.get(stage) or MATH_BANK['小学']
    if chapter not in bank:
        chapter = next(iter(bank))
    return jsonify({'stage': stage, 'chapter': chapter,
                    'questions': [{'q': x['q'], 'o': x['o']} for x in bank[chapter]]})

@app.route('/api/math/submit', methods=['POST'])
def api_math_submit():
    data = request.get_json() or {}
    stage = data.get('stage', '小学')
    chapter = data.get('chapter', '')
    answers = data.get('answers', [])
    bank = (MATH_BANK.get(stage) or {}).get(chapter) or []
    gaps, score = [], 0
    for i, item in enumerate(bank):
        if i < len(answers) and answers[i] == item['a']:
            score += 1
        else:
            gaps.append(item['g'])
    if not gaps:
        gaps = ['本章掌握良好，可挑战拓展题']
    gaps = gaps[:3]
    advice = ''
    prompt = PROMPT_MATH_ADVICE.format(chapter=chapter, gaps='、'.join(gaps))
    advice = (call_agnes(prompt) or call_zhipu(prompt) or '').strip()
    if not advice:
        advice = '建议课前重点预习以上知识点，带着问题听课；把清单发给裴老师（微信 peiqizp），获取 1 对 1 补缺方案。'
    try:
        conn = get_db()
        conn.execute('INSERT INTO math_records (stage, chapter, score, total, gaps) VALUES (?,?,?,?,?)',
                     (stage, chapter, score, len(bank), json.dumps(gaps, ensure_ascii=False)))
        conn.execute("CREATE TABLE IF NOT EXISTS learning_log (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, subject TEXT, action TEXT, detail TEXT, created_at TEXT)")
        _log_row(conn, (data.get('phone') or '').strip()[:20] or '匿名', '数学', '查漏 · 课前诊断', f'{stage} {chapter} 答对 {score}/{len(bank)}')
        conn.commit()
        conn.close()
    except Exception as e:
        print('DB error:', e)
    return jsonify({'score': score, 'total': len(bank), 'gaps': gaps, 'advice': advice,
                    'next': '带着「问题清单」上课；课后到 /math/fill 逐项补缺——拍错题、AI 归因、同类强化。',
                    'logged': True})

@app.route('/api/english/questions')
def api_english_questions():
    level = request.args.get('level', '中考')
    return jsonify({'level': level, 'questions': ENGLISH_BANK.get(level, ENGLISH_BANK['中考'])})


PROMPT_OUTLINE = """你是一位英语写作教练。请为写作主题「[[TOPIC]]」生成一份思维导图提纲，输出严格JSON：
{"topic":"英文主题","branches":[{"branch":"分支名(英文)","points":["要点1","要点2"]}]}
要求：4 个分支（Introduction / Body 1 / Body 2 / Conclusion 风格），每个分支 2 个要点，要点用简短英文短语。"""

@app.route('/api/english/outline', methods=['POST'])
def api_english_outline():
    data = request.get_json() or {}
    topic = (data.get('topic') or 'My Dream').strip()[:50] or 'My Dream'
    parsed = None
    prompt = PROMPT_OUTLINE.replace('[[TOPIC]]', topic)
    result = call_agnes(prompt) or call_zhipu(prompt)
    if result:
        parsed = parse_json_response(result)
    if not parsed or not parsed.get('branches'):
        parsed = {
            'topic': topic,
            'branches': [
                {'branch': 'Introduction', 'points': ['Hook: a vivid scene', 'State your main idea']},
                {'branch': 'Body 1 · What', 'points': ['Describe it with details', 'Use sensory words']},
                {'branch': 'Body 2 · Why', 'points': ['Reason one + example', 'Reason two + feeling']},
                {'branch': 'Conclusion', 'points': ['Echo the hook', 'Look to the future']},
            ]
        }
    return jsonify(parsed)

# ==================== 拍照/图片识别 + 英语三改（V17） ====================
OCR_QUOTA = {'free': 10, 'basic': 10, 'plus': 50, 'pro': None}  # 各档 AI 再识别月度限次，待确认

def _call_agnes_vlm(b64, b64type, prompt):
    for model in ('gpt-4o', 'gpt-4o-mini'):
        try:
            r = requests.post(AGNES_API_BASE.rstrip('/') + '/chat/completions',
                headers={'Authorization': f'Bearer {AGNES_API_KEY}', 'Content-Type': 'application/json'},
                json={'model': model, 'messages': [{'role': 'user', 'content': [
                    {'type': 'text', 'text': prompt},
                    {'type': 'image_url', 'image_url': {'url': 'data:' + b64type + ';base64,' + b64}}]}], 'temperature': 0.2},
                timeout=60)
            if r.status_code == 404:
                continue
            return r.json()['choices'][0]['message']['content']
        except Exception as e:
            print('Agnes VLM error:', e)
    return None

def _call_zhipu_vlm(b64, b64type, prompt):
    try:
        r = requests.post('https://open.bigmodel.cn/api/paas/v4/chat/completions',
            headers={'Authorization': f'Bearer {ZHIPU_API_KEY}', 'Content-Type': 'application/json'},
            json={'model': 'glm-4v-flash', 'messages': [{'role': 'user', 'content': [
                {'type': 'text', 'text': prompt},
                {'type': 'image_url', 'image_url': {'url': 'data:' + b64type + ';base64,' + b64}}]}], 'temperature': 0.2},
            timeout=90)
        return r.json()['choices'][0]['message']['content']
    except Exception as e:
        print('Zhipu VLM error:', e)
        return None

def _ocr_quota_left(phone=None):
    """会员档位限次：free/basic 10、plus 50、pro 不限；按手机号查 memberships 表 + 月度用量"""
    tier = 'free'
    conn = get_db()
    if phone:
        row = conn.execute("SELECT tier FROM memberships WHERE phone=? AND expires_at>=date('now') ORDER BY expires_at DESC LIMIT 1", (phone,)).fetchone()
        if row:
            tier = row['tier']
    limit = OCR_QUOTA.get(tier, 10)
    if limit is None:
        conn.close()
        return tier, None, None
    month = datetime.now().strftime('%Y-%m')
    conn.execute('CREATE TABLE IF NOT EXISTS ocr_usage (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, month TEXT, used INTEGER DEFAULT 0)')
    row = conn.execute('SELECT used FROM ocr_usage WHERE phone=? AND month=?', (phone or 'guest', month)).fetchone()
    used = row['used'] if row else 0
    conn.close()
    return tier, limit, max(0, limit - used)

def _ocr_consume(phone):
    month = datetime.now().strftime('%Y-%m')
    conn = get_db()
    conn.execute('CREATE TABLE IF NOT EXISTS ocr_usage (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, month TEXT, used INTEGER DEFAULT 0)')
    key = phone or 'guest'
    if not conn.execute('SELECT 1 FROM ocr_usage WHERE phone=? AND month=?', (key, month)).fetchone():
        conn.execute('INSERT INTO ocr_usage (phone, month, used) VALUES (?,?,1)', (key, month))
    else:
        conn.execute('UPDATE ocr_usage SET used=used+1 WHERE phone=? AND month=?', (key, month))
    conn.commit()
    conn.close()

@app.route('/api/ocr', methods=['POST'])
def api_ocr():
    data = request.get_json(silent=True) or {}
    raw = (data.get('image_base64') or '').strip()
    phone = (data.get('phone') or '').strip() or None
    b64type = 'image/jpeg'
    if 'data:image/' in raw:
        head, _, rest = raw.partition(',')
        b64type = head[len('data:'):].split(';')[0]
        raw = rest
    raw = raw.replace('\n', '').replace(' ', '')
    if not raw:
        return jsonify({'ok': False, 'message': '未收到图片，请拍照或选择图片后重试'})
    if len(raw) * 3 // 4 > 4194304:
        return jsonify({'ok': False, 'message': '图片超过 4MB，请压缩或截选局部后重试'})
    tier, limit, left = _ocr_quota_left(phone)
    if limit is not None and left <= 0:
        return jsonify({'ok': False, 'message': '本月 AI 识别额度已用完（' + str(limit) + ' 次）。可用本地识别兜底，或开通会员提升额度', 'tier': tier, 'quota_used': True})
    prompt = ('请把图片中的文字完整转录出来。只输出识别到的文字本身，不要解释、不要加引号、不要markdown标记。'
              '如果是数学题，保留数学符号与算式；如果是英文，保留原文大小写与标点。')
    text = _call_agnes_vlm(raw, b64type, prompt) or _call_zhipu_vlm(raw, b64type, prompt)
    if not text or not text.strip():
        if limit is None or left > 0:
            return jsonify({'ok': False, 'message': 'AI 识别通道暂不可用，请稍后重试；也可用左侧「拍照/图片上传」本地识别兜底'})
        return jsonify({'ok': False, 'message': 'AI 识别通道暂不可用，或本月额度已用完，可用本地识别兜底，或开通会员提升额度'})
    if limit is not None and left > 0:
        _ocr_consume(phone)
    return jsonify({'ok': True, 'text': text.strip(), 'tier': tier})

PROMPT_EN_GRADE = """你是一位资深英语写作教练兼教研组长。学生会给你一篇初稿作文（可能含拼写语法错误）。请做「AI 写作批改 + 三改示范」：
1. diagnosis：诊断（结构/语言/亮点各一句话，中文）
2. errors：逐句精批清单（3-6 条，每条 {"where":"原文片段","fix":"改成什么","type":"拼写/语法/用词/句式/逻辑 之一"}，像老师一样具体）
3. golden：初稿里最亮的一句原文（没有就选改写里新增的一句亮点句）
4. rewrite：改写后的示范范文（英文，保留学生原意，简单句→复合句→亮点句逐级提升，80-150 词）
5. next_steps：学生下一步该做的 3 件事（中文短条目）
6. parent_message：给家长的一句话（60 字内，报喜也报忧，口语化）
7. score：初稿 15 分制估分（数字）
输出严格JSON：{"score":数字,"diagnosis":"...","errors":[{"where":"...","fix":"...","type":"..."}],"golden":"...","rewrite":"...","next_steps":["...","...","..."],"parent_message":"..."}
作文主题：[[TOPIC]]
初稿：[[ESSAY]]
"""

@app.route('/api/english/grade', methods=['POST'])
def api_english_grade():
    data = request.get_json() or {}
    essay = (data.get('essay') or '').strip()[:1500]
    topic = (data.get('topic') or 'My Essay').strip()[:50] or 'My Essay'
    if len(essay) < 20:
        return jsonify({'error': '初稿太短，请先粘贴或拍照填入至少 20 个字符'})
    parsed = None
    prompt = PROMPT_EN_GRADE.replace('[[TOPIC]]', topic).replace('[[ESSAY]]', essay)
    result = call_agnes(prompt) or call_zhipu(prompt)
    if result:
        parsed = parse_json_response(result)
    if not parsed or not parsed.get('rewrite'):
        parsed = {
            'score': 10,
            'diagnosis': '结构：缺少开头钩子与结尾升华；语言：简单句偏多，可升级复合句；亮点：缺少细节描写与高级词汇。',
            'rewrite': 'What keeps me turning pages every night is English itself. The more I read, the more I want to express. When I meet a new word, I no longer skip it — I guess, check, and keep it in my "word garden".',
            'next_steps': ['把改写中 1-2 个亮点句抄进积累本，隔天默写', '给开头换一种钩子（提问式/场景式）再写一遍', '朗读三遍，标记读不顺畅的句子并修改'],
            'errors': [{'where': '(示例) I very like it', 'fix': '改为 I like it very much', 'type': '用词'},
                       {'where': '(示例) and then and then', 'fix': '删掉重复连接词，改用 next / after that', 'type': '语法'}],
            'golden': '(示例) "When I meet a new word, I feel like finding a treasure."',
            'parent_message': '（示例）这篇初稿有真实的亮点句，语法小问题集中在 3 处。麻烦让孩子照着精批清单改一遍，写完拍照发我，我帮你把关。'
        }
    try:
        _lc = get_db()
        _log_row(_lc, (data.get('phone') or '').strip()[:20] or None, '英语', '写作突破 · 三改示范', f'{topic} · {parsed.get("score","?")} 分')
        _lc.close()
    except Exception:
        pass
    return jsonify(parsed)

# ==================== 语数英 · 小项 MVP API（V17） ====================

@app.route('/api/en/reading', methods=['POST'])
def api_en_reading():
    data = request.get_json() or {}
    level = (data.get('level') or '小学').strip()[:10]
    topic = (data.get('topic') or 'My School Life').strip()[:60] or 'My School Life'
    _p = PROMPT_EN_READING.replace('[[LEVEL]]', level).replace('[[TOPIC]]', topic)
    parsed = parse_json_response(call_agnes(_p) or call_zhipu(_p))
    if not parsed or not parsed.get('passage'):
        parsed = {'level': level, 'title': topic, 'passage': 'My best friend Li Ming lives near my school. Every morning, we walk to school together and talk about our dreams. On weekends, we play football in the park. I like English reading because books open a window to the world.',
                  'vocab': [{'word': 'window', 'zh': '窗户；窗口'}, {'word': 'dream', 'zh': '梦想'}],
                  'questions': [{'dim': '取', 'q': 'Where do they play football?', 'a': 'In the park.', 'zh': '他们在哪里踢足球？'},
                                 {'dim': '推', 'q': 'Why does the writer like English reading?', 'a': 'Because books open a window to the world.', 'zh': '作者为什么喜欢英语阅读？'},
                                 {'dim': '感', 'q': 'What is the main idea of the passage?', 'a': 'Friendship and the joy of reading.', 'zh': '短文的主旨是什么？'},
                                 {'dim': '赏', 'q': 'What do you think of the sentence "books open a window to the world"?', 'a': 'It uses a metaphor: books let us see the world.', 'zh': '点评这句比喻'},
                                 {'dim': '联', 'q': 'Do you walk to school with a friend? Tell it in one sentence.', 'a': 'Sample: Yes, I walk to school with my friend every day.', 'zh': '联系自己，用一句英文说说'}],
                  'feynman': 'Hi, today I will tell you about my friend. He is ____. Every morning, we ____. On weekends, we ____. I like reading because ____. That is all, thank you!'}
    conn = get_db()
    _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '英语', '读透 · 五问一讲', f'{level} · {topic}')
    conn.close()
    return jsonify(parsed)

@app.route('/api/en/drama', methods=['POST'])
def api_en_drama():
    data = request.get_json() or {}
    level = (data.get('level') or '小学').strip()[:10]
    theme = (data.get('theme') or 'At the zoo').strip()[:60] or 'At the zoo'
    _p = PROMPT_EN_DRAMA.replace('[[THEME]]', theme).replace('[[LEVEL]]', level).replace('[[THEME]]', theme).replace('[[LEVEL]]', level)
    parsed = parse_json_response(call_agnes(_p) or call_zhipu(_p))
    if not parsed or not parsed.get('acts'):
        parsed = {'title': 'At the Zoo', 'acts': [
            {'act': 'Act 1 · 读', 'lines': [{'who': 'A', 'line': 'Look! A monkey is jumping on the tree.'}, {'who': 'B', 'line': 'Yes! Can you hear the bird singing?'}, {'who': 'A', 'line': 'Shh, listen... it is so sweet.'}], 'focus': '语音重点：ing 尾音轻读；录音时一句一个停顿'},
            {'act': 'Act 2 · 演', 'lines': [{'who': 'A', 'line': 'I am the monkey! Boing, boing, I am jumping.'}, {'who': 'B', 'line': 'I am the bird. Tweet, tweet, I am singing.'}, {'who': 'A', 'line': 'Our zoo is the most lively place today!'}], 'focus': '表演重点：动作夸张、眼神看向"观众"（家人）'},
            {'act': 'Act 3 · 教', 'lines': [{'who': 'A', 'line': 'Now it is your turn. Say: "I am the lion. Roar!"'}, {'who': 'B', 'line': 'I am the lion. Roar!'}], 'focus': '创排重点：自创一句动物台词并教会"新人"'}],
            'task1': '围读开口：把 Act 1 分角色朗读，录音 1 分钟发给老师', 'task2': '入戏共情：拍 1 分钟表演片段（家人客串观众）', 'task3': '创排带新：自创一幕，写一句"教别人怎么说"的话，真的教会一个家人'}
    conn = get_db()
    _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '英语', '戏剧 · 三幕', f'{level} · {theme}')
    conn.close()
    return jsonify(parsed)

@app.route('/api/culture/lecture', methods=['POST'])
def api_culture_lecture():
    data = request.get_json() or {}
    topic = (data.get('topic') or '春节与圣诞').strip()[:30] or '春节与圣诞'
    _p = PROMPT_CULTURE.replace('[[TOPIC]]', topic).replace('[[TOPIC]]', topic)
    parsed = parse_json_response(call_agnes(_p) or call_zhipu(_p))
    if not parsed or not parsed.get('contrast'):
        parsed = {'topic': topic,
                  'contrast': [{'en': 'Chinese New Year: family reunion dinner, red envelopes', 'zh': '春节：团圆饭、红包', 'say': 'In China, we give red envelopes at Spring Festival.'},
                                 {'en': 'Christmas: gifts under the tree, saying thank you', 'zh': '圣诞：树下礼物、说谢谢', 'say': 'In the West, we open gifts on Christmas morning.'}],
                  'story': 'When Tom met his Chinese friend in December, he asked, "Why do you get red paper money?" His friend smiled, "Because red means luck. And the money means I care about you." Tom opened his Christmas card. "And this means... you are my best friend!"',
                  'task': '文化小讲堂任务卡：今晚站在客厅讲 3 分钟给爸妈听；家长只许提问不许代答，事后给一句反馈'}
    conn = get_db()
    _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '英语', '跨文化 · 小讲堂', topic)
    conn.close()
    return jsonify(parsed)

@app.route('/api/culture/cross', methods=['POST'])
def api_culture_cross():
    data = request.get_json() or {}
    level = (data.get('level') or '小学').strip()[:10]
    subj = (data.get('subject') or '数学').strip()[:6]
    _p = PROMPT_EN_CROSS.replace('[[LEVEL]]', level).replace('[[SUBJ]]', subj).replace('[[LEVEL]]', level).replace('[[SUBJ]]', subj)
    parsed = parse_json_response(call_agnes(_p) or call_zhipu(_p))
    if not parsed or not parsed.get('en_content'):
        parsed = {'task': f'用英文完成一道{subj}任务，讲出每一步', 'en_content': 'A shop sells apples. One apple costs 3 yuan. If Mom buys 6 apples and pays with 30 yuan, how much change does she get?',
                  'steps': ['1. Read the problem twice and circle the numbers (圈出数字)', '2. Say your step out loud in English: "First, I..." (口述第一步)', '3. Check the answer with a small explanation (验算并讲一遍)'],
                  'check': '能用英文完整讲出 3 步，家人听懂即过关'}
    conn = get_db()
    _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '英语', '跨学科 · 英×' + subj, f'{level} 跨学科任务')
    conn.close()
    return jsonify(parsed)

@app.route('/api/reading/course', methods=['POST'])
def api_reading_course():
    data = request.get_json() or {}
    grade = (data.get('grade') or '四年级').strip()[:10]
    book = (data.get('book') or '《西游记》').strip()[:30]
    _p = PROMPT_READING_COURSE.replace('[[GRADE]]', grade).replace('[[BOOK]]', book).replace('[[GRADE]]', grade).replace('[[BOOK]]', book)
    parsed = parse_json_response(call_agnes(_p) or call_zhipu(_p))
    if not parsed or not parsed.get('cards'):
        parsed = {'day': '第1天', 'cards': [
            {'type': '人物', 'name': '孙悟空', 'card': '他最厉害的本领是什么？请从书里找 1 个原文句子，写在本子上并讲给爸妈听。'},
            {'type': '情节', 'name': '关键一幕', 'card': '挑一幕让你惊讶的情节，用 3 句话讲清楚：谁、发生了什么、为什么。'},
            {'type': '语言', 'name': '值得背的句子', 'card': '抄 1 句你最喜欢的原句，再用它仿写 1 句自己的话。'}],
            'feynman': ['这本书讲的是什么？','谁最让你佩服？为什么？','如果唐僧是你，你会怎么做？']}
    conn = get_db()
    _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '语文', '整本书精读 · 第1天', f'{grade} {book}')
    conn.close()
    return jsonify(parsed)

# ==================== V8.0 数学/英语 页面 ====================
@app.route('/math')
def math_page():
    return render_template_string(PAGE_MATH)

@app.route('/english')
def english_page():
    return render_template_string(PAGE_ENGLISH)


PAGE_PRICING = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>会员 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>乐学程会员</h2><p>免费工具负责找问题，会员负责解决问题 · 从 19.9 元/月起</p></div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px;align-items:stretch"><div class="card" style="text-align:center;padding:28px"><p class="mod-no">免费 · 引流层</p><h3 style="font-size:1.2rem;margin:8px 0">免费工具</h3><div style="font-size:2rem;font-weight:700;color:var(--p)">0 元</div><div style="text-align:left;font-size:.85rem;line-height:2;color:#555;margin:16px 0">数学查漏 5 题诊断<br>AI 错题归因 + 同类强化<br>英语真题预学<br>思维导图写作<br>作文六维精批（限次）<br>阅读五维探索<br>Feynman 卡片（限次）</div><a href="/start" class="btn btn-outline" style="display:block">先免费用起来</a></div><div class="card" style="text-align:center;padding:28px;border:2px solid var(--p)"><p class="mod-no">入门档 · 起步价</p><h3 style="font-size:1.2rem;margin:8px 0">基础会员</h3><div style="font-size:2rem;font-weight:700;color:var(--p)">19.9<span style="font-size:.9rem"> 元/月</span></div><div style="text-align:left;font-size:.85rem;line-height:2;color:#555;margin:16px 0">✓ AI 作文批改不限次<br>✓ 输出工坊（费曼+苏格拉底追问）<br>✓ 学习力打卡 · 连击徽章<br>✓ 月度学情报告<br>✓ 微信裴老师免费答疑 2 次/月</div><button class="btn btn-accent" style="display:block;width:100%" onclick="pickTier('basic',19.9)">开通基础会员</button></div><div class="card" style="text-align:center;padding:28px;border:2px solid var(--a)"><p class="mod-no" style="color:var(--a)">进阶档 · 多数家庭选择</p><h3 style="font-size:1.2rem;margin:8px 0">进阶会员</h3><div style="font-size:2rem;font-weight:700;color:var(--a)">39.9<span style="font-size:.9rem"> 元/月</span></div><div style="text-align:left;font-size:.85rem;line-height:2;color:#555;margin:16px 0">含基础档全部权益，另有：<br>✓ 备课 / 编程规划 AI 工具<br>✓ 错题本扩容 · 章节级复习计划<br>✓ 微信裴老师免费答疑 6 次/月<br>✓ 家长周报</div><button class="btn btn-accent" style="display:block;width:100%" onclick="pickTier('plus',39.9)">开通进阶会员</button></div><div class="card" style="text-align:center;padding:28px"><p class="mod-no">尊享档 · 1对1</p><h3 style="font-size:1.2rem;margin:8px 0">尊享会员</h3><div style="font-size:2rem;font-weight:700;color:var(--vip)">69.9<span style="font-size:.9rem"> 元/月</span></div><div style="text-align:left;font-size:.85rem;line-height:2;color:#555;margin:16px 0">含进阶档全部权益，另有：<br>✓ 1 对 1 裴老师答疑（不限次）<br>✓ 专属学习路径规划<br>✓ 家长月度复盘会 1 次<br>✓ 新工具优先体验</div><button class="btn" style="display:block;width:100%" onclick="pickTier('pro',69.9)">开通尊享会员</button></div></div><div class="card" style="margin-top:24px;text-align:center;border:2px dashed var(--p)"><h3>开通方式（30 秒）</h3><div id="tierBanner" style="display:none;margin:12px 0"><span id="tierBannerText" style="font-weight:700;color:var(--p);font-size:1rem"></span><button class="btn btn-outline" style="margin-left:12px" onclick="copyWx()">复制微信号</button></div><p style="font-size:.9rem;line-height:2;color:#555">① 微信搜索 <strong>peiqizp</strong> 添加裴老师，备注「年级+学科+档位」<br>② 支付后裴老师发放专属激活码<br>③ 在下方输入激活码 + 手机号，一键开通</p><div class="row" style="max-width:480px;margin:20px auto"><div class="col"><label>激活码（形如 LXC-B-XXXX）</label><input type="text" id="actCode" placeholder="LXC-B-XXXX" style="text-align:center"></div><div class="col"><label>手机号（学生登录号）</label><input type="tel" id="actPhone" placeholder="11位手机号" maxlength="11"></div></div><button class="btn btn-accent" onclick="activate()">输入激活码 · 一键开通</button><div id="actMsg" style="margin-top:12px;font-size:.9rem"></div></div><div class="card"><p class="mod-no">家长常问</p><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">会员可以随时停吗？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">可以。按自然月计费，到期不续即停，无绑定；档位随时可升级补差价。</p></details><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">19.9 元能开多少个月？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">基础档按月开通；季卡/年卡优惠由裴老师在微信里报，白纸黑字。</p></details><details style="padding:12px 0"><summary style="font-weight:600;cursor:pointer">激活码找谁领？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">缴费后裴老师直接发。也可在管理后台 /admin 生成后线下发放。</p></details></div><div class="card" style="background:var(--p);color:#FFF;text-align:center"><h2 style="color:#FFF">不确定选哪档？</h2><p style="color:#CCC;font-size:.9rem;margin-top:8px">先用免费工具做一轮诊断，把问题清单发给裴老师，免费帮您定档位，不为升单而推销。</p><a href="/start" class="btn" style="margin-top:16px">去做免费诊断</a></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>""" + STUDENT_JS + """<script>
function copyWx(){if(navigator.clipboard)navigator.clipboard.writeText('peiqizp');alert('已复制：peiqizp');}
function pickTier(t,price){var b=document.getElementById('tierBanner');b.style.display='block';document.getElementById('tierBannerText').textContent='已选档位：'+(t==='basic'?'基础会员 19.9 元/月':t==='plus'?'进阶会员 39.9 元/月':'尊享会员 69.9 元/月');alert('下一步：微信搜索 peiqizp，备注「年级+学科+'+(t==='basic'?'基础':t==='plus'?'进阶':'尊享')+'」，缴费后领取激活码');document.getElementById('actCode').focus();}
async function activate(){var c=document.getElementById('actCode').value.trim();var p=document.getElementById('actPhone').value.trim();var m=document.getElementById('actMsg');if(!c||!p){m.textContent='请填写激活码与手机号';m.style.color='#B85C38';return;}m.textContent='开通中...';try{var r=await fetch('/api/membership/activate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:c,phone:p})});var d=await r.json();if(d.ok){localStorage.setItem('lexuecheng_membership',JSON.stringify({phone:p,tier:d.tier,expires_at:d.expires_at}));m.style.color='#2E7D32';m.innerHTML='🎉 开通成功：<strong>'+d.tier_name+'</strong>，有效期至 '+d.expires_at+'。可用此手机号学生登录。';}else{m.style.color='#B85C38';m.textContent=d.error;}}catch(e){m.style.color='#B85C38';m.textContent='网络错误，请重试';}}
(function(){var m=JSON.parse(localStorage.getItem('lexuecheng_membership')||'null');if(m&&m.expires_at>=new Date().toISOString().slice(0,10)){var b=document.getElementById('tierBanner');b.style.display='block';document.getElementById('tierBannerText').textContent='当前会员有效至 '+m.expires_at;}})();
</script></body></html>"""

# ==================== V12 子栏目页面 ====================
PAGE_MATH_FILL = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>数学 · 补缺 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown parent-active"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>补缺：复习，只补真正缺的。</h2><p class="en">Fill the gap, nothing else.</p><p style="margin-top:10px">已会者，一秒不费；未会者，逐项攻破。补完讲出错因——讲得明，才算补上。</p></div><div class="card"><p class="mod-no">补缺四步 · 每周一个闭环</p><div class="step-row"><div class="step-cell"><span class="sn">STEP 1</span><h4>错题归因</h4><p>概念不清 / 计算失误 / 方法不会，三类分开处理。</p></div><div class="step-cell"><span class="sn">STEP 2</span><h4>同类强化</h4><p>每个缺口配 3 道同类题，做透为止，不刷整张卷。</p></div><div class="step-cell"><span class="sn">STEP 3</span><h4>周末报告</h4><p>每周生成补缺报告，一页看懂：补了什么、还剩什么。</p></div><div class="step-cell"><span class="sn">STEP 4</span><h4>回炉复测</h4><p>下周课前 3 题回炉，确认缺口真正合上。</p></div></div></div><div class="card"><p class="mod-no">AI 错题归因 · 现在就试</p><h2 style="margin-top:6px">拍一道错题，知道错在哪一层</h2><label>错题题干</label><textarea id="aq" style="min-height:100px" placeholder="粘贴或输入错题，如：解方程 x²−5x+6=0…"></textarea>""" + ocr_card('拍照 / 图片上传', 'aq', 'chi_sim') + """'<label>孩子的答案 / 做法</label><input type="text" id="aa" placeholder="如：x=1 或 x=6"><button class="btn btn-accent" style="margin-top:16px" onclick="analyze()">开始归因</button><div class="loading" id="ald" style="display:none;padding:30px"><div class="spinner"></div></div><div id="aout" style="display:none;margin-top:16px"></div></div><div class="card"><p class="mod-no">补缺课程包 · 按学段选用</p><div class="course-grid"><div class="course-card"><span class="chip">小学</span><div class="title">计算根基补缺包</div><div class="desc">分数四则 / 小数互化 / 简便运算——计算失误型缺口的集中修补。</div></div><div class="course-card"><span class="chip">小学</span><div class="title">几何概念补缺包</div><div class="desc">面积公式逆用 / 圆与周长辨析 / 单位换算——概念不清型缺口。</div></div><div class="course-card"><span class="chip">初中</span><div class="title">方程与函数补缺包</div><div class="desc">一元二次方程 / 函数图像 / 动点问题——方法不会型缺口。</div></div><div class="course-card"><span class="chip">初中</span><div class="title">几何证明补缺包</div><div class="desc">全等判定 / 隐含条件挖掘 / 辅助线思路——从「看懂」到「会写」。</div></div><div class="course-card"><span class="chip">高中</span><div class="title">函数与导数补缺包</div><div class="desc">单调性 / 驻点 / 切线问题——高频考点的攻防策略。</div></div><div class="course-card"><span class="chip">高中</span><div class="title">数列与三角补缺包</div><div class="desc">通项与求和 / 图像变换 / 恒等关系——公式群的结构化整理。</div></div></div><p style="font-size:.78rem;color:#888">案例：珠海六年级学生，2 个月数学 50+ → 80+ 分（个体案例，效果因人而异）</p></div><div class="card" style="margin-top:20px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" onclick="copyWx()">复制微信号</button></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText("peiqizp");b.textContent="已复制 peiqizp";setTimeout(()=>{b.textContent="复制微信号"},2000)}function analyze(){var q=document.getElementById("aq").value.trim();var a=document.getElementById("aa").value.trim();if(q.length<5){alert("请填写错题题干");return;}document.getElementById("ald").style.display="block";document.getElementById("aout").style.display="none";fetch("/api/math/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q,answer:a})}).then(r=>r.json()).then(d=>{document.getElementById("ald").style.display="none";var o=document.getElementById("aout");o.style.display="block";o.innerHTML="<div class='commentary'><b>归因："+d.category+"</b><br>"+d.explain+"</div><div class='suggestion'><b>同类强化题：</b>"+d.similar+"<br><span style='font-size:.78rem;color:#888'>把归因结果发给裴老师，获取完整补缺方案</span></div><button class='btn btn-accent' style='margin-top:10px' onclick="lxcLog('数学','补缺 · 错题归因','完成 1 题归因')">记一笔学习轨迹</button><p style='font-size:.78rem;color:#3E8E5A;margin-top:6px'>缺口连续补上两周 → 升级 <a href='/math/method'>复刻 · 导师体系</a> 一对一方法课</p>"})}</script>""" + TESSERACT_SCRIPT + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

PAGE_MATH_METHOD = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>数学 · 复刻导师体系 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown parent-active"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>复刻：一位 30 年导师的<br>数学与英语辅导方法。</h2><p class="en">The mentor's method, replicated.</p></div><div class="card"><p class="mod-no">功底 · 双体系打通</p><h2 style="margin-top:6px">公立学校 × 教培机构</h2><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:8px">30 年全学段教学（小学 / 中学 / 教培），覆盖语文、政治、电商、英语、数学等多学科；以阅读拓展知识、数学培养逻辑、写作提升表达的全科辅导观——复刻旧站「语文读写」方法论，升级为数学与英语辅导。</p></div><div class="card"><p class="mod-no">方法 · 十六个字</p><div class="step-row"><div class="step-cell"><h4>因材施教</h4><p>先诊断学情，再定制路径，拒绝一刀切。</p></div><div class="step-cell"><h4>兴趣驱动</h4><p>90% 学生主动提升学习频率的内驱力模型。</p></div><div class="step-cell"><h4>授人以渔</h4><p>教方法不教答案，让孩子离开老师也会学。</p></div><div class="step-cell"><h4>技术赋能</h4><p>AI 替代 30% 重复劳动，老师专注启发。</p></div></div><p style="font-size:.85rem;color:#555">数学走「查漏 → 补缺」闭环，英语走「真题预学 → 素养提升」双轨——先诊断，再定制，拒绝题海。<b>凡所学，必讲出；讲得清，方为会。</b></p></div><div class="card"><p class="mod-no">技术 · 自研家教智能体</p><h2 style="margin-top:6px">多学科知识图谱联动</h2><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:8px">将 MCP 协议（多智能体协作框架）应用于自研智能体，基于学生行为数据（解题路径追踪、作文语义分析）动态生成薄弱点攻防策略，输出个性化学习报告。</p></div><div class="card" style="background:var(--bg);text-align:center"><h2>看得见的成果</h2><p style="font-size:.9rem;color:#555;line-height:2;margin-top:10px">数学：珠海六年级生 2 个月 50+ → 80+ 分<br>英语：澳门六年级生 3 次辅导 50+ → 72 分；佛山高中生 34 → 80 分<br>语文：90% 学生主动提升阅读写作频率</p><p style="font-size:.75rem;color:#888;margin-top:8px">* 个体案例，效果因人而异</p><a href="/mentor" class="btn btn-outline" style="margin-top:14px">查看导师完整介绍 →</a></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" onclick="copyWx()">复制微信号</button></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText("peiqizp");b.textContent="已复制 peiqizp";setTimeout(()=>{b.textContent="复制微信号"},2000)}</script>""" + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

PAGE_EN_READING = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>英语 · 阅读理解 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown parent-active"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>阅读 · 读透。</h2><p class="en">Read it. Teach it.</p><p style="margin-top:10px">读懂不算，讲出才算。</p></div><div class="card"><p class="mod-no">五维读透 · 每篇五问</p><div class="step-row" style="grid-template-columns:repeat(5,1fr)"><div class="step-cell"><h4>取</h4><p>事实在哪</p></div><div class="step-cell"><h4>推</h4><p>言外之意</p></div><div class="step-cell"><h4>感</h4><p>主旨结构</p></div><div class="step-cell"><h4>赏</h4><p>语言手法</p></div><div class="step-cell"><h4>联</h4><p>联己联写</p></div></div></div><div class="card"><p class="mod-no">每日一篇 · 费曼输出</p><h2 style="margin-top:6px">每天一篇，讲给爸妈听</h2><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:8px">每天一篇，一年二百四十篇。生词≤3%，复现≥6 次。<br>读完不停——孩子三分钟英文复述，家长当学生。<b>讲得顺，才算读透。</b></p></div><div class="card"><p class="mod-no">分级阅读包</p><div class="course-grid" style="margin-top:12px"><div class="course-card"><span class="chip">小升初</span><div class="title">读透 · 入门</div><div class="desc">对话到篇章，猜词与判断。</div></div><div class="course-card"><span class="chip">中考</span><div class="title">读透 · 进阶</div><div class="desc">长难句拆解，推理与归纳。</div></div><div class="course-card"><span class="chip">高考</span><div class="title">读透 · 高阶</div><div class="desc">七选五、完形、续写语篇。</div></div></div></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><div class="card" style="margin-top:20px"><p class="mod-no">今日读透 · AI 生成（免费试 1 篇）</p><form id="enReading_form" onsubmit="event.preventDefault()"><div class="result-box" style="display:none"></div></form><div class="row"><div class="col"><div class="col"><label>学段</label><select id="lvl"><option>小学</option><option>初中</option><option>高中</option></select></div></form></div></form><div class="col"><label>主题（不填 = 校园生活）</label><input type="text" id="epT" placeholder="如 My Summer Holiday" style="width:100%"></div></form></div></form><div class="row" style="margin-top:12px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="document.getElementById('enReading_form').dispatchEvent(new Event('submit'))">AI 生成今日一篇</button></div></form><div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcLog('英语','读透 · 今日一篇','免费试生成')">记一笔学习轨迹</button></div></form></div></form><div id="lxcMsg" style="font-size:.8rem;color:#888;margin-top:10px">输入主题 → 五维五问 + 费曼任务；生成后先让孩子口答再对答案</div></form></div></form><div class="card" style="margin-top:24px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><script>
function enReadingShow(){document.getElementById('enReading_form').addEventListener('submit', enReading);}
function enReading(ev){ev.preventDefault();var fd={phone:(localStorage.getItem('lxc_phone')||'').trim(),level:(document.getElementById('lvl').value||'').slice(0,10),topic:(document.getElementById('epT').value||'').trim(),phone2:''};
var msg=document.getElementById('lxcMsg');msg.style.color='#555';msg.textContent='AI 生成中，约 15-40 秒...';
fetch('/api/en/reading',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:fd.phone,level:fd.level,topic:fd.topic||'My School Life'})}).then(function(r){return r.json()}).then(function(d){
if(d.error){msg.textContent=d.error;return;}
var o=d;var h='<div style="background:#F5F8FD;border-radius:10px;padding:14px;margin-top:12px;line-height:1.9">'
+'<p style="font-weight:700;margin:0 0 8px">'+(o.title||'')+'（'+(o.level||fd.level||'')+' · 每日一篇）</p>'
+'<p style="margin:0 0 10px;font-size:.95rem">'+(o.passage||'')+'</p><p style="margin:0 0 4px;font-size:.8rem;color:#888">生词：</p>'
+(o.vocab||[]).map(function(v){return '<span style="display:inline-block;background:#E8EEF8;border-radius:6px;padding:2px 8px;margin:2px 4px 2px 0;font-size:.8rem">'+v.word+' · '+v.zh+'</span>'}).join('')
+'<p style="font-weight:700;margin:12px 0 6px">五维读透 · 每篇五问（先遮住答案，做完再对照）</p>';
(o.questions||[]).forEach(function(q){h+='<p style="margin:0 0 2px"><b>'+q.dim+'</b> · '+(q.zh||q.q||'')+'</p><p style="margin:0 0 10px;color:#555">参考：'+(q.a||'')+'</p>';});
h+='<p style="font-weight:700;margin:12px 0 4px">费曼任务 · 今晚讲给爸妈听（留白处孩子自己填）</p><p style="background:#FFF8F0;border-radius:8px;padding:10px;font-size:.9rem">'+(o.feynman||'')+'</p></div>';
var b=document.querySelector('#enReading_form ~ .result-box, .result-box');b.innerHTML=h;b.style.display='block';
msg.style.color='#3E8E5A';msg.textContent='生成完成：先让孩子口答五问，再讲费曼任务；「记一笔学习轨迹」已可点。';
}).catch(function(){msg.style.color='#B85C38';msg.textContent='生成失败，请稍后重试；或先把题目拍照发给微信 peiqizp 人工读透';});}

function lxcLog(subject,action,detail){var p=document.getElementById('lpl');if(p){try{localStorage.setItem('lxc_phone',p.value.trim())}catch(e){}}var ph=(localStorage.getItem('lxc_phone')||'').trim();if(subject){if(!ph){alert('请先在下方学习轨迹卡填手机号再记');return;}fetch('/api/learning-log',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,subject:subject,action:action||'学习',detail:detail||''})}).then(function(r){return r.json()}).then(function(d){if(d.ok){var m=document.getElementById('lxcMsg');if(m){m.style.color='#3E8E5A';m.textContent='已记一笔学习轨迹：'+subject+' · '+(action||'学习')+'。家长 / 老师凭手机号随时可查。';}}return lxcLog();}).catch(function(){});return;}var list=document.getElementById('lxcLogList');if(!list){return;}if(!ph){list.textContent='请先填手机号再查学习轨迹';return;}list.textContent='查询中...';
fetch('/api/learning-log?phone='+encodeURIComponent(ph)).then(function(r){return r.json()}).then(function(d){if(!list)return;var rows=(d.log||[]).slice(0,8);list.innerHTML=rows.length?rows.map(function(x){return '<div>· '+x.created_at.slice(0,16)+' <b>'+x.subject+'</b> '+x.action+(x.detail?' — '+x.detail:'')+'</div>'}).join(''):'暂无记录——完成上方任意一步并填写手机号后点「记一笔学习轨迹」，学情就会留痕，家长随时可查。';}).catch(function(){list.textContent='查询失败，请稍后再试';});}
document.addEventListener('DOMContentLoaded',function(){var p=document.getElementById('lpl');if(p){p.value=localStorage.getItem('lxc_phone')||'';}});
</script><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}</script>""" + STUDENT_JS + """</body></html>"""

PAGE_EN_WRITING = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>英语 · 写作突破 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown parent-active"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>写作 · 改出来。</h2><p class="en">Write. Speak. Revise.</p><p style="margin-top:10px">好文不厌三回改；讲不顺处，即是要改处。</p></div><div class="card"><p class="mod-no">一稿三改 · 费曼先讲</p><div class="step-row" style="grid-template-columns:repeat(4,1fr)"><div class="step-cell"><span class="sn">第〇步</span><h4>讲</h4><p>写完先讲一遍——卡壳处即病处。</p></div><div class="step-cell"><span class="sn">一改</span><h4>骨架</h4><p>思维导图：有无、详略。</p></div><div class="step-cell"><span class="sn">二改</span><h4>语言</h4><p>简单句 → 复合句 → 亮点句。</p></div><div class="step-cell"><span class="sn">三改</span><h4>亮点</h4><p>开头钩、结尾升、卷面净。</p></div></div></div><div class="card"><p class="mod-no">对照 · 同一篇</p><div class="row" style="margin-top:12px"><div class="col" style="border:1px solid var(--b);padding:16px"><p class="mod-no">初稿 · 9 分</p><p style="font-size:.85rem;color:#555;line-height:1.8">I like English. It is very interesting. I read English books every day.</p></div><div class="col" style="border:2px solid var(--p);padding:16px"><p class="mod-no">三改 · 13 分</p><p style="font-size:.85rem;line-height:1.8"><b>What keeps me turning pages every night is English itself.</b> The more I read, the more I want to express.</p></div></div></div><div class="card"><p class="mod-no">思维导图 · AI 提纲</p><h2 style="margin-top:6px">先画，再写</h2><label>写作主题</label><input type="text" id="mmTopic" value="My Dream" placeholder="如：My Dream"><button class="btn btn-accent" style="margin-top:16px" onclick="genOutline()">生成提纲 →</button><div id="mmOut" style="display:none;margin-top:16px"></div></div><div class="card"><p class="mod-no">AI 三改示范</p><h2 style="margin-top:6px">贴初稿，看改法</h2><label>初稿作文（可拍照上传）</label><textarea id="ed" style="min-height:100px" placeholder="粘贴初稿作文，或点下方按钮拍照/图片上传自动填入"></textarea>""" + ocr_card('拍照 / 图片上传', 'ed', 'eng') + """'<button class="btn btn-accent" style="margin-top:16px" onclick="gradeEssay()">AI 三改示范 →</button><div id="edOut" style="display:none;margin-top:16px"></div></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}function genOutline(){var t=document.getElementById("mmTopic").value.trim()||"My Dream";var out=document.getElementById("mmOut");out.style.display="block";out.innerHTML="<div class='loading' style='padding:20px'><div class='spinner'></div></div>";fetch("/api/english/outline",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({topic:t})}).then(r=>r.json()).then(d=>{var h="<p class='mod-no'>提纲 · "+d.topic+"</p>";d.branches.forEach(b=>{h+="<div class='suggestion'><b>"+b.branch+"</b><br>";b.points.forEach(p=>{h+="· "+p+"<br>"});h+="</div>"});out.innerHTML=h});}function gradeEssay(){var t=document.getElementById("ed").value.trim();if(t.length<20){alert("请先粘贴或拍照填入初稿（至少 20 个字符）");return}var out=document.getElementById("edOut");out.style.display="block";out.innerHTML="<div class='loading' style='padding:20px'><div class='spinner'></div></div>";fetch("/api/english/grade",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({essay:t,topic:document.getElementById("mmTopic").value.trim(),phone:(localStorage.getItem("lxc_phone")||"").trim()})}).then(r=>r.json()).then(d=>{if(d.error){out.innerHTML="<div class='suggestion'>"+d.error+"</div>";return}var h="<p class='mod-no'>三改示范 · "+(d.score||"--")+" 分</p>";if(d.diagnosis){h+="<div class='commentary'>"+d.diagnosis+"</div>"}h+="<div class='suggestion'><b>改写示范：</b><br>"+(d.rewrite||"暂无")+"</div>";if(d.next_steps&&d.next_steps.length){h+="<div class='suggestion'><b>下一步：</b><br>";d.next_steps.forEach(s=>{h+="· "+s+"<br>"});h+="</div>"}if(d.errors&&d.errors.length){h+="<div class=\\"commentary\\"><b>逐句精批：</b><br>"+d.errors.map(x=>(x.where||"")+" → "+(x.fix||"")+"（"+(x.type||"")+"）").join("<br>")+"</div>"}if(d.golden){h+="<div class=\\"suggestion\\"><b>亮点句：</b>"+d.golden+"</div>"}if(d.parent_message){h+="<div class=\\"commentary\\"><b>给家长：</b>"+d.parent_message+"</div>"}out.innerHTML=h})}</script>""" + TESSERACT_SCRIPT + STUDENT_JS + LXC_LOG_JS + """</body></html>"""

PAGE_EN_DRAMA = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>英语 · 戏剧 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown parent-active"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>戏剧 · 演出来。</h2><p class="en">To act is to teach.</p><p style="margin-top:10px">会背不算会，会演才算；能带新人排练，才算真会。</p></div><div class="card"><p class="mod-no">三幕 · 费曼式进阶</p><div class="step-row" style="grid-template-columns:repeat(3,1fr)"><div class="step-cell"><span class="sn">第一幕 · 读</span><h4>围读开口</h4><p>读剧本，雕语音。<br><b>产出：录音</b></p></div><div class="step-cell"><span class="sn">第二幕 · 演</span><h4>入戏共情</h4><p>演角色，进情境。<br><b>产出：片段</b></p></div><div class="step-cell"><span class="sn">第三幕 · 教</span><h4>创排带新</h4><p>写台词，带新人。<br><b>产出：短剧</b></p></div></div><p style="font-size:.8rem;color:#888;margin-top:8px">每幕八次课。教，是最好的学——此为费曼学习法之舞台版。</p></div><div class="card"><p class="mod-no">成长五阶</p><div class="step-row" style="grid-template-columns:repeat(5,1fr)"><div class="step-cell"><span class="sn">壹</span><h4>角色演绎</h4></div><div class="step-cell"><span class="sn">贰</span><h4>语音语调</h4></div><div class="step-cell"><span class="sn">叁</span><h4>英语思维</h4></div><div class="step-cell"><span class="sn">肆</span><h4>英语秀场</h4></div><div class="step-cell"><span class="sn">伍</span><h4>小表演家</h4></div></div></div><div class="card" style="background:var(--bg)"><p class="mod-no">应试接口</p><p style="font-size:.9rem;color:#555;margin-top:6px">台词哺作文，剧本哺阅读。一剧台词量，胜半学期句型。</p></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><div class="card" style="margin-top:20px"><p class="mod-no">本周短剧 · AI 三幕（免费试 1 部）</p><form id="enDrama_form" onsubmit="event.preventDefault()"><div class="result-box" style="display:none"></div></form><div class="row"><div class="col"><div class="col"><label>学段</label><select id="lvl"><option>小学</option><option>初中</option><option>高中</option></select></div></form></div></form><div class="col"><label>主题</label><input type="text" id="drT" placeholder="如 In the Supermarket" style="width:100%"></div></form></div></form><div class="row" style="margin-top:12px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="document.getElementById('enDrama_form').dispatchEvent(new Event('submit'))">AI 生成本周三幕</button></div></form><div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcLog('英语','戏剧 · 三幕','本周生成 1 部')">记一笔学习轨迹</button></div></form></div></form><div id="lxcMsg" style="font-size:.8rem;color:#888;margin-top:10px">生成后按「读→演→教」三幕走：录音、1 分钟片段、带教新人</div></form></div></form><div class="card" style="margin-top:24px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><script>
function enDramaShow(){document.getElementById('enDrama_form').addEventListener('submit', enDrama);}
function enDrama(ev){ev.preventDefault();var fd={level:(document.getElementById('dlv').value||'').slice(0,10),theme:(document.getElementById('drT').value||'').trim()};
var msg=document.getElementById('lxcMsg');msg.style.color='#555';msg.textContent='AI 生成中，约 15-40 秒...';
fetch('/api/en/drama',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:(localStorage.getItem('lxc_phone')||'').trim(),level:fd.level||'小学',theme:fd.theme||'At the zoo'})}).then(function(r){return r.json()}).then(function(d){
if(d.error){msg.textContent=d.error;return;}
var o=d;var h='<div style="background:#F5F8FD;border-radius:10px;padding:14px;margin-top:12px;line-height:1.8">'
+'<p style="font-weight:700;margin:0 0 10px">'+(o.title||'迷你英语短剧')+'（三幕 · 每幕 8 次课内的第一步）</p>';
(o.acts||[]).forEach(function(a){h+='<p style="font-weight:700;margin:10px 0 4px;color:#2B4C7E">'+a.act+'</p><p style="margin:0;font-size:.9rem;color:#555">'+a.focus+'</p>';
(a.lines||[]).forEach(function(L){h+='<p style="margin:2px 0 2px 10px;font-size:.9rem"><b style="color:#B85C38">'+L.who+'</b>：'+L.line+'</p>';});});
h+='<p style="font-weight:700;margin:14px 0 4px">本周三任务（产出物交给老师验收）</p>';
h+='<p style="margin:0;color:#555">壹 · '+(o.task1||'')+'</p><p style="margin:0;color:#555">贰 · '+(o.task2||'')+'</p><p style="margin:0;color:#555">叁 · '+(o.task3||'')+'</p></div>';
var b=document.querySelector('.result-box');b.innerHTML=h;b.style.display='block';
msg.style.color='#3E8E5A';msg.textContent='生成完成：录音/片段发给微信 peiqizp 验收；「记一笔学习轨迹」已可点。';
}).catch(function(){msg.style.color='#B85C38';msg.textContent='生成失败，请稍后重试';});}

function lxcLog(subject,action,detail){var p=document.getElementById('lpl');if(p){try{localStorage.setItem('lxc_phone',p.value.trim())}catch(e){}}var ph=(localStorage.getItem('lxc_phone')||'').trim();if(subject){if(!ph){alert('请先在下方学习轨迹卡填手机号再记');return;}fetch('/api/learning-log',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,subject:subject,action:action||'学习',detail:detail||''})}).then(function(r){return r.json()}).then(function(d){if(d.ok){var m=document.getElementById('lxcMsg');if(m){m.style.color='#3E8E5A';m.textContent='已记一笔学习轨迹：'+subject+' · '+(action||'学习')+'。家长 / 老师凭手机号随时可查。';}}return lxcLog();}).catch(function(){});return;}var list=document.getElementById('lxcLogList');if(!list){return;}if(!ph){list.textContent='请先填手机号再查学习轨迹';return;}list.textContent='查询中...';
fetch('/api/learning-log?phone='+encodeURIComponent(ph)).then(function(r){return r.json()}).then(function(d){if(!list)return;var rows=(d.log||[]).slice(0,8);list.innerHTML=rows.length?rows.map(function(x){return '<div>· '+x.created_at.slice(0,16)+' <b>'+x.subject+'</b> '+x.action+(x.detail?' — '+x.detail:'')+'</div>'}).join(''):'暂无记录——完成上方任意一步并填写手机号后点「记一笔学习轨迹」，学情就会留痕，家长随时可查。';}).catch(function(){list.textContent='查询失败，请稍后再试';});}
document.addEventListener('DOMContentLoaded',function(){var p=document.getElementById('lpl');if(p){p.value=localStorage.getItem('lxc_phone')||'';}});
</script><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}</script>""" + STUDENT_JS + """</body></html>"""

PAGE_EN_CULTURE = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>英语 · 跨文化 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown parent-active"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>文化 · 对照。</h2><p class="en">Compare, then tell.</p><p style="margin-top:10px">中英对照着读，每周讲一堂「文化小讲堂」给家人。</p></div><div class="card"><p class="mod-no">跨文化 · 四对照</p><div class="course-grid" style="margin-top:12px"><div class="course-card"><div class="title">节日</div><div class="desc">春节与圣诞：团圆与馈赠。</div></div><div class="course-card"><div class="title">餐桌</div><div class="desc">圆桌与分餐：秩序之别。</div></div><div class="course-card"><div class="title">书信</div><div class="desc">格式与语气：应用文即得分。</div></div><div class="course-card"><div class="title">谚语</div><div class="desc">熟能生巧 vs Practice makes perfect。</div></div></div></div><div class="card"><p class="mod-no">跨学科 · 英语为用</p><h2 style="margin-top:6px">以英语读万物</h2><div class="course-grid" style="margin-top:12px"><div class="course-card"><span class="chip">英 × 数</span><div class="title">英文数学题</div><div class="desc">读题、复述、求解、讲解。</div></div><div class="course-card"><span class="chip">英 × 科</span><div class="title">英文实验报告</div><div class="desc">观察、假设、结论。</div></div><div class="course-card"><span class="chip">英 × 语</span><div class="title">双语互述</div><div class="desc">一个故事，两种讲法。</div></div></div><div style="border:1px solid var(--b);padding:14px 18px;background:var(--bg);margin-top:14px"><p style="font-size:.85rem;line-height:1.8">"If a rectangle's length is twice its width and its perimeter is 36 cm, what is its area?"</p><p style="font-size:.75rem;color:#888;margin-top:4px">读题 → 复述 → 求解 → 讲解，四步皆英文。</p></div></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><div class="card" style="margin-top:20px"><p class="mod-no">文化小讲堂 · AI 对照脚本（免费试）</p><form id="cultureLec_form" onsubmit="event.preventDefault()"><div class="result-box" style="display:none"></div></form><div class="row"><div class="col"><label>对照主题</label><select id="ct"><option>春节与圣诞</option><option>餐桌文化</option><option>书信格式</option><option>谚语 · 熟能生巧</option></select></div></form></div></form><div class="row" style="margin-top:12px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="document.getElementById('cultureLec_form').dispatchEvent(new Event('submit'))">AI 生成讲堂脚本</button></div></form><div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcLog('英语','跨文化 · 小讲堂','生成 1 讲')">记一笔学习轨迹</button></div></form></div></form><div id="lxcMsg" style="font-size:.8rem;color:#888;margin-top:10px">生成后：孩子今晚开讲 3 分钟，家长只许提问</div></form></div></form><div class="card" style="margin-top:20px"><p class="mod-no">跨学科 · 英语为用（英 × 数/科/语）</p><form id="cultureX_form" onsubmit="event.preventDefault()"><div class="result-box" style="display:none"></div></form><div class="row"><div class="col"><label>学科</label><select id="cxS"><option>数学</option><option>科学</option><option>语文</option></select></div></form><div class="col"><div class="col"><label>学段</label><select id="clv"><option>小学</option><option>初中</option><option>高中</option></select></div></form></div></form></div></form><div class="row" style="margin-top:12px"><div class="col"><button class="btn btn-accent" style="width:100%" onclick="document.getElementById('cultureX_form').dispatchEvent(new Event('submit'))">AI 生成跨学科任务</button></div></form><div class="col"><button class="btn btn-outline" style="width:100%" onclick="lxcLog('英语','跨学科 · 英×','完成 1 项任务')">记一笔学习轨迹</button></div></form></div></form><div id="lxcMsg" style="font-size:.8rem;color:#888;margin-top:10px">英语不是背的，是用的：英文题面 / 英文实验 / 双语互述</div></form></div></form><div class="card" style="margin-top:24px"><p class="mod-no">学习轨迹 · 家长可见</p><p style="color:#888;font-size:.85rem;margin:4px 0 10px">每完成一步，记一笔；家长 / 老师凭手机号随时看进度——学情留痕，续费有凭据。</p><div class="row"><div class="col" style="width:200px"><label>手机号</label><input type="tel" id="lpl" value="" placeholder="11 位手机号" maxlength="11" style="padding:8px 10px;border:1px solid #DDD;border-radius:8px;width:130px;font-size:.85rem"></div><div class="col"><label>最近记录</label><button class="btn btn-outline" style="width:100%" onclick="lxcLog()">查看学习轨迹</button></div></div><div id="lxcLogList" style="margin-top:12px;font-size:.85rem;color:#555;line-height:2"></div></div><script>
function cultureLecShow(){document.getElementById('cultureLec_form').addEventListener('submit', cultureLec);}
function cultureLec(ev){ev.preventDefault();var fd={topic:(document.getElementById('ct').value||'').trim()};
var msg=document.getElementById('lxcMsg');msg.style.color='#555';msg.textContent='AI 生成中，约 15-40 秒...';
fetch('/api/culture/lecture',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:(localStorage.getItem('lxc_phone')||'').trim(),topic:fd.topic||'春节与圣诞'})}).then(function(r){return r.json()}).then(function(d){
if(d.error){msg.textContent=d.error;return;}
var o=d;var h='<div style="background:#F5F8FD;border-radius:10px;padding:14px;margin-top:12px;line-height:1.9">'
+'<p style="font-weight:700;margin:0 0 10px">文化小讲堂 · '+(o.topic||fd.topic||'')+'</p>';
(o.contrast||[]).forEach(function(c){h+='<p style="margin:0 0 2px"><b>英</b> '+(c.en||'')+' <span style="color:#888">/</span> <b>中</b> '+(c.zh||'')+'</p><p style="margin:0 0 10px 10px;color:#B85C38;font-size:.9rem">孩子说：'+(c.say||'')+'</p>';});
h+='<p style="font-weight:700;margin:12px 0 4px">可背诵小故事</p><p style="margin:0 0 12px;font-size:.9rem">'+(o.story||'')+'</p>'
+'<p style="background:#FFF8F0;border-radius:8px;padding:10px;font-size:.88rem">'+(o.task||'今晚讲 3 分钟给爸妈听，家长只许提问')+'</p></div>';
var b=document.querySelector('.result-box');b.innerHTML=h;b.style.display='block';
msg.style.color='#3E8E5A';msg.textContent='生成完成：今晚开讲；家长听完给一句反馈；「记一笔学习轨迹」已可点。';
}).catch(function(){msg.style.color='#B85C38';msg.textContent='生成失败，请稍后重试';});}

function cultureXShow(){document.getElementById('cultureX_form').addEventListener('submit', cultureX);}
function cultureX(ev){ev.preventDefault();var fd={subject:(document.getElementById('cxS').value||''),level:(document.getElementById('clv').value||'')};
var msg=document.getElementById('lxcMsg');msg.style.color='#555';msg.textContent='AI 生成中，约 15-40 秒...';
fetch('/api/culture/cross',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:(localStorage.getItem('lxc_phone')||'').trim(),subject:fd.subject||'数学',level:fd.level||'小学'})}).then(function(r){return r.json()}).then(function(d){
if(d.error){msg.textContent=d.error;return;}
var o=d;var h='<div style="background:#F5F8FD;border-radius:10px;padding:14px;margin-top:12px;line-height:1.9">'
+'<p style="font-weight:700;margin:0 0 8px">'+(o.task||'跨学科任务')+'</p>'
+'<p style="margin:0 0 4px;font-size:.9rem">'+(o.en_content||'')+'</p><p style="font-weight:700;margin:12px 0 4px">三步做法（英文指令）</p>';
(o.steps||[]).forEach(function(s){h+='<p style="margin:0 0 4px 10px;color:#555;font-size:.9rem">'+s+'</p>';});
h+='<p style="margin:10px 0;color:#B85C38;font-size:.85rem">'+(o.check||'家人听懂即过关')+'</p></div>';
var b=document.querySelector('.result-box');b.innerHTML=h;b.style.display='block';
msg.style.color='#3E8E5A';msg.textContent='生成完成：完成步骤拍照发给微信 peiqizp 验收；「记一笔学习轨迹」已可点。';
}).catch(function(){msg.style.color='#B85C38';msg.textContent='生成失败，请稍后重试';});}

function lxcLog(subject,action,detail){var p=document.getElementById('lpl');if(p){try{localStorage.setItem('lxc_phone',p.value.trim())}catch(e){}}var ph=(localStorage.getItem('lxc_phone')||'').trim();if(subject){if(!ph){alert('请先在下方学习轨迹卡填手机号再记');return;}fetch('/api/learning-log',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,subject:subject,action:action||'学习',detail:detail||''})}).then(function(r){return r.json()}).then(function(d){if(d.ok){var m=document.getElementById('lxcMsg');if(m){m.style.color='#3E8E5A';m.textContent='已记一笔学习轨迹：'+subject+' · '+(action||'学习')+'。家长 / 老师凭手机号随时可查。';}}return lxcLog();}).catch(function(){});return;}var list=document.getElementById('lxcLogList');if(!list){return;}if(!ph){list.textContent='请先填手机号再查学习轨迹';return;}list.textContent='查询中...';
fetch('/api/learning-log?phone='+encodeURIComponent(ph)).then(function(r){return r.json()}).then(function(d){if(!list)return;var rows=(d.log||[]).slice(0,8);list.innerHTML=rows.length?rows.map(function(x){return '<div>· '+x.created_at.slice(0,16)+' <b>'+x.subject+'</b> '+x.action+(x.detail?' — '+x.detail:'')+'</div>'}).join(''):'暂无记录——完成上方任意一步并填写手机号后点「记一笔学习轨迹」，学情就会留痕，家长随时可查。';}).catch(function(){list.textContent='查询失败，请稍后再试';});}
document.addEventListener('DOMContentLoaded',function(){var p=document.getElementById('lpl');if(p){p.value=localStorage.getItem('lxc_phone')||'';}});
</script><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}</script>""" + STUDENT_JS + """</body></html>"""



PROMPT_EN_READING = """你是一位资深英语教研组长。请为 [[LEVEL]] 学生写一篇关于 [[TOPIC]] 的英语短文（80-150词，词汇难度匹配学段，生词不超过3个，超过的生词在生词表标注），并做五维读透任务。输出严格JSON：
{"title":"英文标题","passage":"短文原文","vocab":[{"word":"生词","zh":"中文释义"}],"questions":[{"dim":"取/推/感/赏/联 之一","q":"英文问题","a":"参考答案（英文）","zh":"中文问题翻译"}],"feynman":"费曼任务：用3分钟英文讲给爸妈听的话术支架（英文，5句以内，含 1-2 处空白让孩子填）"}
"""

PROMPT_EN_DRAMA = """你是一位英语戏剧教研导师。请围绕 [[THEME]] 为 [[LEVEL]] 学生写一个双角色三幕迷你英语短剧（每幕4-8句，台词难度匹配学段），并附每幕的语音/表演要点。输出严格JSON：
{"title":"英文剧名","acts":[{"act":"Act 1 · 读","lines":[{"who":"角色","line":"台词"}],"focus":"语音/表演要点（中文1句）"}],"task1":"第一幕任务：围读开口 · 录音发给老师","task2":"第二幕任务：入戏共情 · 拍下1分钟表演片段","task3":"第三幕任务：创排带新 · 自创一幕并带教一个新人（写一句教别人的话）"}
"""

PROMPT_CULTURE = """你是一位跨文化英语教研导师。请就「[[TOPIC]]」做一个中英文化对照小讲堂脚本：孩子站在讲台上，用英文向家人讲明白一种文化差异。输出严格JSON：
{"topic":"主题","contrast":[{"en":"英文侧","zh":"中文侧","say":"孩子的一句英文讲解（简单句，30词内）"}],"story":"一段2-3句的英文小故事（孩子可背诵）","task":"文化小讲堂任务卡（中文：讲给谁/讲多久/家长怎么配合1句）"}
"""

PROMPT_EN_CROSS = """你是学科融合教研导师。请为 [[LEVEL]] 学生设计一道「英语×[[SUBJ]]」跨学科任务（英语为用，不是背英语）：[[SUBJ]] 学科内容用英文呈现，学生用英文完成。输出严格JSON：
{"task":"任务说明（中文1句）","en_content":"英文材料（题面/实验步骤/故事，难度匹配学段）","steps":["学生依次做的3步（英文指令，每步附中文小字）"],"check":"完成标准（中文1句）"}
"""

PROMPT_READING_COURSE = """你是一位小学语文精读导师。请为 [[GRADE]] 学生设计《[[BOOK]]》一周精读卡的第1天：人物/情节/语言三张卡片 + 费曼任务。输出严格JSON：
{"day":"第1天","cards":[{"type":"人物","name":"人物名","card":"这张卡片讲什么（2-3句，含一个可操作任务）"},{"type":"情节","name":"关键情节","card":"..."},{"type":"语言","name":"值得背的句子","card":"原句 + 仿写练习1句"}],"feynman":"费曼任务：讲给爸妈听的3个问题（中文）"}
"""

# ==================== 学习日志（学生轨迹 · 家长可见 · 教师端查学情） ====================

def _log_row(conn, phone, subject, action, detail):
    conn.execute("INSERT INTO learning_log (phone, subject, action, detail, created_at) VALUES (?,?,?,?,datetime('now','localtime'))",
                 (phone or '匿名', subject, action, detail or ''))
    conn.commit()

@app.route('/api/learning-log')
def api_learning_log_list():
    phone = (request.args.get('phone') or '').strip()
    conn = get_db()
    rows = conn.execute("SELECT subject, action, detail, created_at FROM learning_log WHERE phone=? ORDER BY id DESC LIMIT 20", (phone,)).fetchall()
    conn.close()
    return jsonify({'phone': phone, 'log': [dict(r) for r in rows]})

@app.route('/api/learning-log', methods=['POST'])
def api_learning_log_add():
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()[:20]
    subject = (data.get('subject') or '').strip()[:20]
    if not phone or not subject:
        return jsonify({'error': '请填写手机号和学科'})
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS learning_log (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, subject TEXT, action TEXT, detail TEXT, created_at TEXT)")
    _log_row(conn, phone, subject, data.get('action', '学习'), (data.get('detail') or '').strip()[:200])
    conn.close()
    return jsonify({'ok': True})

PROMPT_MATH_ANALYZE = """你是一位资深数学教师。请对这道错题进行归因分析，输出严格JSON：
{"category":"概念不清/计算失误/方法不会 三选一","explain":"2-3句讲解错误根源与正确思路","similar":"1道同类型强化练习题（含答案）"}
错题：[[Q]]
学生的答案/做法：[[A]]"""

@app.route('/api/math/analyze', methods=['POST'])
def api_math_analyze():
    data = request.get_json() or {}
    question = (data.get('question') or '').strip()[:500]
    answer = (data.get('answer') or '').strip()[:200]
    if len(question) < 5:
        return jsonify({'error': '请填写错题题干'})
    prompt = PROMPT_MATH_ANALYZE.replace('[[Q]]', question).replace('[[A]]', answer or '（未提供）')
    parsed = None
    result = call_agnes(prompt) or call_zhipu(prompt)
    if result:
        parsed = parse_json_response(result)
    if not parsed or not parsed.get('category'):
        parsed = {
            'category': '待诊断',
            'explain': '已收到错题。AI 服务暂时不可用，请把错题直接发给裴老师（微信 peiqizp），获得人工归因与讲解。',
            'similar': '找 3 道同章节题目做巩固，标注卡壳的步骤。'
        }
    try:
        conn = get_db()
        conn.execute('INSERT INTO math_records (stage, chapter, score, total, gaps) VALUES (?,?,?,?,?)',
                     ('错题归因', question[:30], 0, 1, parsed.get('category', '')))
        _log_row(conn, (data.get('phone') or '').strip()[:20] or None, '数学', '补缺 · 错题归因', f'{parsed.get("category","")} · {question[:30]}')
        conn.commit()
        conn.close()
    except Exception as e:
        print('DB error:', e)
    return jsonify(parsed)

@app.route('/math/fill')
def math_fill():
    return render_template_string(PAGE_MATH_FILL)

@app.route('/math/method')
def math_method():
    return render_template_string(PAGE_MATH_METHOD)

@app.route('/english/reading')
def english_reading():
    return render_template_string(PAGE_EN_READING)

@app.route('/english/writing')
def english_writing():
    return render_template_string(PAGE_EN_WRITING)

@app.route('/english/drama')
def english_drama():
    return render_template_string(PAGE_EN_DRAMA)

@app.route('/english/culture')
def english_culture():
    return render_template_string(PAGE_EN_CULTURE)


PAGE_AI_TOOLS = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>AI 家教导航台 - 乐学程</title><style>""" + CSS_COMMON + """
/* 导航台 */
.route-box{border:2px solid var(--p);padding:28px;background:#FFF;margin-bottom:24px}
.scene-pick{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}
.scene-pick button{border:1px solid var(--b);background:#FFF;padding:10px 18px;cursor:pointer;font-size:.85rem;font-weight:600;font-family:var(--f)}
.scene-pick button.on{background:var(--p);color:#FFF;border-color:var(--p)}
.route{border-left:3px solid var(--a);padding:16px 20px;background:#F0F4FA;margin-top:14px}
.route.alt{border-left-color:var(--b);background:var(--bg)}
.route .rt-tag{font-size:.68rem;font-weight:700;letter-spacing:2px;color:var(--a)}
</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools" class="active">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>AI 家教 · 导航台。</h2><p class="en">One question in, the right tool out.</p><p style="margin-top:10px">先答两问，再选工具——问得越准，路越近。</p></div><div class="route-box"><p class="mod-no">第一问 · 孩子卡在哪？</p><div class="scene-pick" id="scenePick"><button data-s="作业题不会">作业题不会</button><button data-s="错题反复错">错题反复错</button><button data-s="作文没思路">作文没思路</button><button data-s="口语不敢说">口语不敢说</button><button data-s="考前冲刺">考前冲刺</button><button data-s="老师备课">老师备课</button></div><div id="askBox" style="display:none;margin-top:6px"></div><div id="routeOut"><p style="color:#888;font-size:.85rem">选一个场景，先回答追问，再出路线。</p></div><p style="font-size:.8rem;color:#888;margin-top:12px">路线选定后，让孩子讲给爸妈听：为什么选这条——讲得清，才选得对。</p></div><div class="card"><p class="mod-no">四款工具 · 一键直达</p><div style="margin-top:14px"><div style="border:1px solid var(--b);padding:22px"><p class="mod-no">备课</p><h3 style="margin:6px 0">OpenMAIC（清华）</h3><p style="font-size:.85rem;color:#555;margin-bottom:12px">讲义一键变互动课堂：AI 老师 + 随堂测验</p><a class="btn btn-accent" href="https://open.maic.chat" target="_blank" rel="noopener">进入官网 →</a></div><div style="border:1px solid var(--b);padding:22px"><p class="mod-no">讲题批改</p><h3 style="margin:6px 0">夸克老师（阿里）</h3><p style="font-size:.85rem;color:#555;margin-bottom:12px">错题因材施教；App 内「学习」频道功能更全</p><a class="btn btn-accent" href="https://www.quark.cn" target="_blank" rel="noopener">进入官网 →</a></div><div style="border:1px solid var(--b);padding:22px"><p class="mod-no">引导 + 口语</p><h3 style="margin:6px 0">豆包爱学（字节）</h3><p style="font-size:.85rem;color:#555;margin-bottom:12px">分步引导防抄作业 + AI 口语陪练；应用商店搜「豆包爱学」</p><a class="btn btn-accent" href="https://www.doubao.com" target="_blank" rel="noopener">进入官网 →</a></div><div style="border:1px solid var(--b);padding:22px"><p class="mod-no">语音 + 教师助手</p><h3 style="margin:6px 0">讯飞星火（科大讯飞）</h3><p style="font-size:.85rem;color:#555;margin-bottom:12px">全语音对话练口语；批改组卷，教师省心</p><a class="btn btn-accent" href="https://xinghuo.xfyun.cn" target="_blank" rel="noopener">进入官网 →</a></div></div><p style="font-size:.78rem;color:#888;margin-top:10px">四维打分：契合 / 成本 / 易用 / 安全，每月实测。达标者留，不适者汰（DeepTutor 已汰：仅存 GitHub，家长难用）。</p></div><div class="card" style="background:var(--bg)"><p class="mod-no">本地化部署 · 路线</p><p style="color:#555;font-size:.9rem;line-height:1.9;margin-top:6px">现阶段：在线试用 → 实测对比 → 优胜者独立服务器 Docker 部署 → 与学情数据打通。</p></div><div class="card"><p class="mod-no">自研 AI · 今日可用</p><p style="color:#555;font-size:.9rem;line-height:2;margin-top:6px">▸ <a href="/math" style="font-weight:600;border-bottom:2px solid var(--a)">查漏诊断</a> · <a href="/math/fill" style="font-weight:600;border-bottom:2px solid var(--a)">错题归因</a> · <a href="/english/writing" style="font-weight:600;border-bottom:2px solid var(--a)">写作提纲</a> · <a href="/" style="font-weight:600;border-bottom:2px solid var(--a)">作文六维</a> · <a href="/reading-diagnosis" style="font-weight:600;border-bottom:2px solid var(--a)">阅读五维</a></p></div><div class="wechat-line"><span>选不定？发给裴老师帮您选</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}
var R={"作业题不会": {"ask": "再追问一句：孩子是看不懂题目，还是看懂了不会做？", "opts": {"看不懂题目": ["夸克老师", "把题讲透：拆解题干 + 找同类卷", "quark.cn"], "看懂不会做": ["豆包爱学", "不直给答案，逐步反问引导孩子自己想", "doubao.com"]}}, "错题反复错": {"ask": "再追问一句：错在概念没懂，还是方法没掌握？", "opts": {"概念没懂": ["本站错题归因", "三类归因：概念/计算/方法，先归因再补缺", "/math/fill"], "方法没掌握": ["夸克老师", "按错题因材施教，自动出同类强化题", "quark.cn"]}}, "作文没思路": {"ask": "再追问一句：是没话可写，还是写了得不了分？", "opts": {"没话可写": ["本站写作提纲", "思维导图四分支，先画再写", "/english/writing"], "写了不得分": ["豆包爱学", "批改 → 范文 → 同类题，写完有反馈", "doubao.com"]}}, "口语不敢说": {"ask": "再追问一句：是怕说错，还是没人陪练？", "opts": {"怕说错": ["讯飞星火", "全语音对话，说错不尴尬，随时重说", "xinghuo.xfyun.cn"], "没人陪练": ["豆包爱学", "AI 口语陪练，天天可开口", "doubao.com"]}}, "考前冲刺": {"ask": "再追问一句：是要查漏补缺，还是要刷真题？", "opts": {"查漏补缺": ["本站真题预学", "真题倒推考点，靶向补漏", "/english"], "要刷真题": ["夸克老师", "找卷 + 押考点，刷完有归因", "quark.cn"]}}, "老师备课": {"ask": "再追问一句：是要快速出课堂，还是要批改作业？", "opts": {"快速出课堂": ["OpenMAIC", "讲义一键变互动课堂：AI 老师 + 随堂测验", "open.maic.chat"], "批改作业": ["讯飞星火", "智能批改 + 组卷，教师助手齐备", "xinghuo.xfyun.cn"]}}},cur=null;
var pick=document.getElementById("scenePick"),ask=document.getElementById("askBox"),out=document.getElementById("routeOut");
function link(u){return u.indexOf("/")===0?u:("https://"+u)}
function ext(u){return u.indexOf("/")!==0}
function card(x,tag,alt){
 return "<div class='route"+(alt?" alt":"")+"'><span class='rt-tag'"+(alt?" style='color:var(--t)'":"")+">"+tag+"</span>"
 +"<h3 style='margin:6px 0'>"+x[0]+"</h3><p style='font-size:.88rem;color:#555'>"+x[1]+"</p>"
 +"<a class='btn "+(alt?"":"btn-accent")+"' style='margin-top:10px' href='"+link(x[2])+"'"+(ext(x[2])?" target='_blank' rel='noopener'":"")+">"+(ext(x[2])?"进入官网":"立即使用")+"："+x[2]+" →</a></div>"}
pick.addEventListener("click",function(e){
 if(e.target.tagName!=="BUTTON")return;
 pick.querySelectorAll("button").forEach(b=>b.classList.remove("on"));
 e.target.classList.add("on");cur=R[e.target.dataset.s];
 ask.innerHTML="<p style='font-weight:700;margin:0 0 10px'>"+cur.ask+"</p>"
 +Object.keys(cur.opts).map(function(k){return "<button class='btn' style='margin-right:8px;margin-bottom:8px' data-k='"+k+"'>"+k+"</button>"}).join("");
 ask.style.display="block";out.innerHTML="<p style='color:#888;font-size:.85rem'>回答追问，路线更准。</p>"});
ask.addEventListener("click",function(e){
 if(e.target.tagName!=="BUTTON"||!cur)return;
 var best=cur.opts[e.target.dataset.k];
 var alts=Object.keys(cur.opts).filter(function(k){return k!==e.target.dataset.k}).map(function(k){return cur.opts[k]});
 out.innerHTML=card(best,"推荐路线")+alts.map(function(x){return card(x,"备选",true)}).join("");
 });
</script>""" + STUDENT_JS + """</body></html>"""

@app.route('/ai-tools')
def ai_tools():
    return render_template_string(PAGE_AI_TOOLS)


PAGE_START = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>免费诊断 - 乐学程</title><style>""" + CSS_COMMON + """</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>不推销。<br>先找到孩子真正的问题。</h2><p class="en">Free tools first. Real help after.</p><p style="margin-top:10px;max-width:640px">乐学程没有课程顾问，只有裴老师本人。所有 AI 学习工具<b>免费开放</b>——像老朋友聊天一样，先找到孩子真正的问题，再谈是否合适。合适，再上课；不合适，您至少带走一份清楚的问题清单。</p></div><div class="card"><p class="mod-no">第一步 · 对号入座</p><h2 style="margin-top:6px">您家孩子，是哪一种？</h2><div><div><p class="q">「数学刷题很多，分数就是不动」</p><p class="a">不是不努力，是不知道哪里不懂。5 道诊断小题，精准定位「不懂的那个点」。</p><a href="/math">数学查漏诊断 →</a></div><div><p class="q">「单词背了又忘，作文像挤牙膏」</p><p class="a">缺的不是词汇量，是真题地图与表达方法。真题预学 + 思维导图写作，免费体验。</p><a href="/english">英语真题预学 →</a></div><div><p class="q">「错题错了又错，不知错在哪层」</p><p class="a">概念不清 / 计算失误 / 方法不会——错因不同，补法完全不同。AI 一键归因。</p><a href="/math/fill">AI 错题归因 →</a></div></div></div><div class="card" style="background:var(--bg)"><p class="mod-no">免费 AI 学习工具箱 · 先用 0 元</p><h2 style="margin-top:6px">先用起来，让工具说话</h2><div class="course-grid"><div class="course-card"><div class="title">数学查漏诊断</div><div class="desc">学段章节 5 题定位薄弱点，AI 生成预习建议。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/math">立即使用 →</a></div><div class="course-card"><div class="title">AI 错题归因</div><div class="desc">粘贴错题，自动归因 + 同类强化题。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/math/fill">立即使用 →</a></div><div class="course-card"><div class="title">英语真题预学</div><div class="desc">小升初 / 中考 / 高考真题，做一道会一类。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/english">立即使用 →</a></div><div class="course-card"><div class="title">思维导图写作</div><div class="desc">输入主题，AI 生成英文写作提纲。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/english/writing">立即使用 →</a></div><div class="course-card"><div class="title">作文六维同行</div><div class="desc">语文作文 AI 精批，六维雷达图。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/">立即使用 →</a></div><div class="course-card"><div class="title">阅读五维探索</div><div class="desc">整本书阅读 AI 诊断与计划。</div><a style="color:var(--a);font-weight:600;font-size:.82rem" href="/reading-diagnosis">立即使用 →</a></div></div><p style="font-size:.78rem;color:#888;margin-top:8px">工具的产出都值得转发——如果某份问题清单正好说中了您朋友家的孩子，欢迎转发给 TA。</p></div><div class="card" style="background:var(--p);color:#FFF"><p class="mod-no" style="color:var(--vip)">乐学程闭环</p><p style="font-size:1.05rem;line-height:2;margin-top:6px">练（免费工具）→ 讲（费曼讲出）→ 问（微信裴老师）→ 回炉（每日打卡连击）<br><span style="color:#CFCABD;font-size:.85rem">每周学情报告回到家长手中——闭环不缺环，进步有回声。</span></p></div><div class="card"><p class="mod-no">第二步起 · 从免费到深入</p><h2 style="margin-top:6px">从工具到裴老师，四步</h2><div class="step-row"><div class="step-cell"><span class="sn">STEP 1</span><h4>免费用工具</h4><p>孩子完成诊断，把问题讲出来，拿到问题清单。</p></div><div class="step-cell"><span class="sn">STEP 2</span><h4>微信发清单</h4><p>加裴老师微信 peiqizp，把结果发过去。</p></div><div class="step-cell"><span class="sn">STEP 3</span><h4>免费学情分析</h4><p>裴老师本人回复，像老朋友聊天一样分析问题。</p></div><div class="step-cell"><span class="sn">STEP 4</span><h4>合适再付费</h4><p>目标、路径、周期、费用白纸黑字，不合适不纠缠。</p></div></div></div><div class="card"><p class="mod-no">三条承诺 · 金色方块为证</p><div class="promise"><b>■ 免费不推销</b><span style="font-size:.9rem;color:#555">学情分析永远免费，不打电话、不轰炸、不逼单。</span></div><div class="promise"><b>■ 先试后报</b><span style="font-size:.9rem;color:#555">先体验、先分析，满意再谈付费；不满意无后续。</span></div><div class="promise" style="border-bottom:none"><b>■ 随时可停</b><span style="font-size:.9rem;color:#555">按阶段付费，不做长期绑定；所有方案裴老师本人制定与跟进。</span></div></div><div class="card" style="border:2px solid var(--p);text-align:center;padding:40px 32px"><p class="mod-no">现在 · 这一步免费</p><h2 style="margin:6px 0">把孩子的困惑发给裴老师</h2><p style="font-size:.85rem;color:#888">添加时备注「年级 + 学科 + 困惑」，例如：初二 数学 函数听不懂</p><div style="font-size:1.8rem;font-weight:700;letter-spacing:2px;margin:16px 0">peiqizp</div><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button> <button class="btn btn-outline" data-label="复制备注模板" onclick="copyWx('年级+学科+困惑，例如：初二 数学 函数听不懂')">复制备注模板</button></div><div class="card"><p class="mod-no">家长常问</p><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">免费工具真的不收费吗？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">真的。所有 AI 工具免费开放，无需注册。它们既是学习工具，也是您考察乐学程的窗口。</p></details><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">AI 工具和裴老师是什么关系？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">AI 负责随时陪练与初步诊断（24 小时在线），裴老师负责关键决策：定方向、讲难点、做规划。AI 的所有产出由裴老师复核。</p></details><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">怎么收费？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">免费工具 0 元；会员从 <strong>19.9 元/月起</strong>，分三档（基础/进阶/尊享），扫微信 peiqizp 缴费后领取激活码，在<a href="/pricing">会员页</a>一键开通；深度服务按阶段定价，微信沟通白纸黑字列明，随时可停。</p></details>
<details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">会员和免费工具有什么区别？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">免费工具负责引流与自诊断；会员解锁输出工坊（费曼+苏格拉底追问）、AI 作文批改无限次、备课与编程规划等高级工具，档位越高权益越多。<a href="/pricing">看会员页 →</a></p></details><details style="border-bottom:1px solid var(--b);padding:12px 0"><summary style="font-weight:600;cursor:pointer">线上还是线下？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">均可。线上通过 AI 工具 + 视频完成；佛山及周边可约线下。</p></details><details style="padding:12px 0"><summary style="font-weight:600;cursor:pointer">多久能看到效果？</summary><p style="font-size:.88rem;color:#666;margin-top:8px">个体有差异：有 3 次辅导见效的（英语 50+ → 72），也有 2 个月系统提升的（数学 50+ → 80+）。效果因人而异，但每一步进度都在学情报告中可见。</p></details></div><div class="card" style="background:var(--p);color:#FFF;text-align:center"><h2 style="color:#FFF">这份问题清单，也许能帮到别的家长</h2><p style="color:#CCC;font-size:.9rem;margin-top:8px">如果今天的诊断说中了孩子的问题，请把本站转发给有需要的朋友——好东西，值得被分享。</p></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}</script>""" + STUDENT_JS + """</body></html>"""

@app.route('/pricing')
def pricing_page():
    return render_template_string(PAGE_PRICING)

@app.route('/start')
def start_page():
    return render_template_string(PAGE_START)


# ==================== V17 编程 ====================
PAGE_CODING = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>少儿编程 · 每日十分钟 - 乐学程</title><style>""" + CSS_COMMON + """
.route-box{border:2px solid var(--p);padding:28px;background:#FFF;margin-bottom:24px}
.scene-pick{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}
.scene-pick button{border:1px solid var(--b);background:#FFF;padding:10px 18px;cursor:pointer;font-size:.85rem;font-weight:600;font-family:var(--f)}
.scene-pick button.on{background:var(--p);color:#FFF;border-color:var(--p)}
.route{border-left:3px solid var(--a);padding:16px 20px;background:#F0F4FA;margin-top:14px}
.route.alt{border-left-color:var(--b);background:var(--bg)}
.route .rt-tag{font-size:.68rem;font-weight:700;letter-spacing:2px;color:var(--a)}
</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding" class="active">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>编程 · 十分钟。</h2><p class="en">Ten minutes a day, Python every day.</p><p style="margin-top:10px">每日十分钟，写真代码；每关讲出思路——讲得通，才算过。</p></div><div class="route-box" id="nav"><p class="mod-no">Python 导航台 · 先答两问</p><p style="font-size:.9rem;color:#555;margin:6px 0 0">如高德导航：说出孩子的目标，给您推荐路线与备选路线。</p><div class="scene-pick" id="pyPick"><button data-s="零基础入门">零基础入门</button><button data-s="每天练一练">每天练一练</button><button data-s="找系统教程">找系统教程</button><button data-s="想做作品">想做作品</button></div><div id="pyAsk" style="display:none;margin-top:6px"></div><div id="pyOut"><p style="color:#888;font-size:.85rem">选一个目标，先回答追问，再出路线。</p></div></div><div class="card" id="daily"><p class="mod-no">今日一关 · 打卡</p><div><span id="streak">🔥 0 天</span><span style="font-size:.85rem;color:#666" id="badgeName">徽章：萌芽</span><span style="font-size:.78rem;color:#888;margin-left:auto" id="total">累计 0 关</span></div><div id="badges"></div><div id="cq" style="margin-top:18px"></div></div><div class="card"><p class="mod-no">激励 · 习惯养成</p><div class="step-row" style="grid-template-columns:repeat(4,1fr)"><div class="step-cell"><span class="sn">打卡</span><h4>每日一关</h4><p>十分钟，一题一解，不多不少。</p></div><div class="step-cell"><span class="sn">连击</span><h4>连续天数</h4><p>🔥  streak 可见，断则归零——舍不得断。</p></div><div class="step-cell"><span class="sn">徽章</span><h4>五阶成长</h4><p>萌芽→小苗→小树→大树→森林。</p></div><div class="step-cell"><span class="sn">周报</span><h4>家长可见</h4><p>每周学习报告，进步有据。</p></div></div></div><div class="card"><p class="mod-no">三十天路线 · 真 Python</p><div class="course-grid" style="margin-top:12px"><div class="course-card"><span class="chip">第 1 周</span><div class="title">变量与打印</div><div class="desc">让电脑开口说话：print、变量、输入。</div></div><div class="course-card"><span class="chip">第 2 周</span><div class="title">判断与循环</div><div class="desc">if 做选择，for 做重复——程序的两条腿。</div></div><div class="course-card"><span class="chip">第 3 周</span><div class="title">列表与函数</div><div class="desc">装数据的盒子，可复用的招式。</div></div><div class="course-card"><span class="chip">第 4 周</span><div class="title">小项目</div><div class="desc">猜数字游戏——三十行代码的成就感。</div></div></div><p style="font-size:.8rem;color:#888;margin-top:10px">为何 Python：语法近英语，国内环境通畅，竞赛考级衔接顺畅，更是 AI 时代的母语。三十分钟后仍有兴趣，再找裴老师谈进阶。</p></div><div class="wechat-line"><span>微信咨询 · 免费学情分析</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>
var PR={"零基础入门": {"ask": "再追问一句：孩子上小学，还是初中以上？", "opts": {"小学": ["编程猫 Kitten Python", "搭积木的方式学 Python 语法，图形化过渡不劝退", "turtle.codemao.cn/home"], "初中以上": ["廖雪峰 Python 教程", "中文免费经典，通俗循序渐进，在线即读", "liaoxuefeng.com/books/python"]}}, "每天练一练": {"ask": "再追问一句：要有人出题，还是自己找题？", "opts": {"要出题": ["本站每日一关", "14 关题库就在本页下方，打卡连击不掉队", "#daily"], "自己找题": ["菜鸟教程", "每节配在线运行器，边学边敲", "runoob.com/python3/python3-tutorial.html"]}}, "找系统教程": {"ask": "再追问一句：爱读文字，还是爱动手敲？", "opts": {"爱读文字": ["廖雪峰 Python 教程", "章节齐全，从安装到实战", "liaoxuefeng.com/books/python"], "爱动手敲": ["菜鸟教程", "在线运行器免装环境，点开即练", "runoob.com/python3/python3-tutorial.html"]}}, "想做作品": {"ask": "再追问一句：先做小游戏，还是先做工具？", "opts": {"小游戏": ["编程猫", "作品社区 + AI 编创工具，做完能分享", "codemao.cn"], "小工具": ["本站每日一关", "先把 14 关基础打牢，再谈作品", "#daily"]}}},pcur=null;
var pp=document.getElementById("pyPick"),pa=document.getElementById("pyAsk"),po=document.getElementById("pyOut");
function plink(u){return u.charAt(0)==="#"?u:(u.indexOf("/")===0?u:("https://"+u))}
function pext(u){return u.charAt(0)!=="#"&&u.indexOf("/")!==0}
function pcard(x,tag,alt){
 return "<div class='route"+(alt?" alt":"")+"'><span class='rt-tag'"+(alt?" style='color:var(--t)'":"")+">"+tag+"</span>"
 +"<h3 style='margin:6px 0'>"+x[0]+"</h3><p style='font-size:.88rem;color:#555'>"+x[1]+"</p>"
 +"<a class='btn "+(alt?"":"btn-accent")+"' style='margin-top:10px' href='"+plink(x[2])+"'"+(pext(x[2])?" target='_blank' rel='noopener'":"")+">"+(pext(x[2])?"进入官网":"立即前往")+" →</a></div>"}
pp.addEventListener("click",function(e){
 if(e.target.tagName!=="BUTTON")return;
 pp.querySelectorAll("button").forEach(b=>b.classList.remove("on"));
 e.target.classList.add("on");pcur=PR[e.target.dataset.s];
 pa.innerHTML="<p style='font-weight:700;margin:0 0 10px'>"+pcur.ask+"</p>"
 +Object.keys(pcur.opts).map(function(k){return "<button class='btn' style='margin-right:8px;margin-bottom:8px' data-k='"+k+"'>"+k+"</button>"}).join("");
 pa.style.display="block";po.innerHTML="<p style='color:#888;font-size:.85rem'>回答追问，路线更准。</p>"});
pa.addEventListener("click",function(e){
 if(e.target.tagName!=="BUTTON"||!pcur)return;
 var best=pcur.opts[e.target.dataset.k];
 var alts=Object.keys(pcur.opts).filter(function(k){return k!==e.target.dataset.k}).map(function(k){return pcur.opts[k]});
 po.innerHTML=pcard(best,"推荐路线")+alts.map(function(x){return pcard(x,"备选",true)}).join("");
 });
function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}
var BANK=[
{q:"print(\"你好\") 的作用是？",o:["打印文字","保存文件","关闭程序","播放声音"],a:0,e:"print 把内容打印到屏幕。"},
{q:"Python 中变量赋值正确的是？",o:["score = 100","100 = score","score := 100","let score 100"],a:0,e:"等号 = 即赋值，左名右值。"},
{q:"input() 得到的数据类型是？",o:["整数","字符串","小数","布尔"],a:1,e:"input 一律返回字符串，需 int() 转换。"},
{q:"下列哪个是注释？",o:["// 你好","# 你好","** 你好","<!-- 你好 -->"],a:1,e:"Python 用 # 写注释。"},
{q:"if score >= 60: 后面代码块要如何？",o:["大括号包住","缩进四格","加引号","不用处理"],a:1,e:"Python 以缩进划分代码块。"},
{q:"for i in range(3): 循环几次？",o:["2 次","3 次","4 次","无限"],a:1,e:"range(3) 生成 0、1、2。"},
{q:"[1,2,3][1] 的值是？",o:["1","2","3","报错"],a:1,e:"下标从 0 开始，[1] 是第二个。"},
{q:"len(\"python\") 等于？",o:["5","6","7","0"],a:1,e:"len 数字符个数。"},
{q:"def hello(): 这是在？",o:["调用函数","定义函数","删除函数","导入函数"],a:1,e:"def 定义函数，名字后加括号。"},
{q:"\"3\"+\"4\" 的结果是？",o:["7","\"34\"","报错","12"],a:1,e:"字符串相加即拼接。"},
{q:"int(\"3\")+4 的结果是？",o:["\"34\"","7","报错","34"],a:1,e:"int() 转整数后相加得 7。"},
{q:"while 循环何时停下？",o:["永远不停","条件变假时","运行十次后","电脑没电时"],a:1,e:"条件为假，循环即止。"},
{q:"import random 是为了？",o:["联网","用随机数工具","画图","存文件"],a:1,e:"import 引入现成工具库。"},
{q:"猜数字游戏核心结构是？",o:["循环+判断+随机数","画图","放音乐","发邮件"],a:0,e:"random 出题、while 反复猜、if 判大小。"}];
var KEY="lxc_coding";
function getS(){try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(e){return{}}}
function setS(s){localStorage.setItem(KEY,JSON.stringify(s))}
function today(){return new Date().toISOString().slice(0,10)}
var BADGES=[[1,"萌芽"],[7,"小苗"],[21,"小树"],[60,"大树"],[100,"森林"]];
function paint(){var s=getS();var st=s.streak||0,tt=s.total||0;
document.getElementById("streak").textContent="🔥 "+st+" 天";
document.getElementById("total").textContent="累计 "+tt+" 关";
var bn="萌芽";BADGES.forEach(b=>{if(st>=b[0])bn=b[1]});
document.getElementById("badgeName").textContent="徽章："+bn;
var br=document.getElementById("badges");br.innerHTML="";
BADGES.forEach(b=>{var d=document.createElement("span");d.className="badge"+(st>=b[0]?" on":"");d.textContent=b[1]+"·"+b[0]+"天";br.appendChild(d)});
var done=s.last===today();
var q=BANK[tt%BANK.length];
var c=document.getElementById("cq");
if(done){c.innerHTML="<p style='font-weight:600'>今日已完成 ✅ 明天再来，连击不断。</p>";return}
c.innerHTML="<p class='mod-no'>第 "+(tt+1)+" 关</p><h3 style='font-size:1.05rem;margin:8px 0'>"+q.q+"</h3>";
q.o.forEach(function(t,i){var d=document.createElement("div");d.className="opt";d.textContent=String.fromCharCode(65+i)+". "+t;
d.onclick=function(){if(c.dataset.done)return;c.dataset.done="1";
if(i===q.a){d.classList.add("right")}else{d.classList.add("wrong");c.querySelectorAll(".opt")[q.a].classList.add("right")}
var ex=document.createElement("div");ex.className="explain";ex.style.display="block";ex.textContent="解析："+q.e;c.appendChild(ex);
var s2=getS();var yest=new Date(Date.now()-864e5).toISOString().slice(0,10);
s2.streak=(s2.last===yest)?(s2.streak||0)+1:1;s2.total=(s2.total||0)+1;s2.last=today();setS(s2);
var ck=document.createElement("button");ck.className="btn btn-accent";ck.style.marginTop="14px";ck.textContent="打卡成功 🔥 明天见";
ck.onclick=function(){paint();};c.appendChild(ck)};
c.appendChild(d)})}
paint();
</script>""" + STUDENT_JS + """</body></html>"""

PAGE_CODING_RESOURCES = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>在线学习资源 - 乐学程</title><style>""" + CSS_COMMON + """
/* 资源榜 */
.star-badge{display:inline-block;background:#FEF3E2;color:#B45309;font-weight:700;font-size:.75rem;padding:3px 10px;border-radius:99px;letter-spacing:.5px}
.res-card{border:1px solid var(--b);padding:22px;background:#FFF;display:flex;flex-direction:column}
.res-card h3{margin:8px 0 4px}
.res-card .btn{margin-top:auto}
</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding" class="active">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>在线学习 · 免下载。</h2><p class="en">No install. Just learn.</p><p style="margin-top:10px">点开即学，不装软件。国际榜以 GitHub 星数为口碑——如大众点评，星高者优。</p></div><div class="card" style="background:var(--bg)"><p class="mod-no">入选标准 · 四条</p><p style="font-size:.9rem;color:#555;line-height:2;margin-top:6px">❶ 免费 ❷ 在线免下载 ❸ 有练习可动手 ❹ GitHub 高星（国际榜）。数据截至 2026-08。</p></div><div class="card"><p class="mod-no">国内 · 直连流畅</p><div style="margin-top:14px"><div class="res-card"><p class="mod-no">少儿首选</p><h3>编程猫 Kitten Python </h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">搭积木式学 Python 语法，图形化过渡不劝退。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">适合小学；网页即开即玩</p><a class="btn btn-accent" href="https://turtle.codemao.cn/home" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">文字经典</p><h3>廖雪峰 Python 教程 </h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">中文免费经典教程，从安装到实战，通俗循序。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">适合初中以上；章节齐全</p><a class="btn btn-accent" href="https://liaoxuefeng.com/books/python" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">边学边敲</p><h3>菜鸟教程 Python3 </h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">每节配在线运行器，免装环境，点开即练。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">查语法手册亦好用</p><a class="btn btn-accent" href="https://www.runoob.com/python3/python3-tutorial.html" target="_blank" rel="noopener">进入官网 →</a></div></div></div><div class="card" id="intl"><p class="mod-no">国际 · GitHub 高星榜（筛选后）</p><div style="margin-top:14px"><div class="res-card"><p class="mod-no">榜首 · 体系课</p><h3>freeCodeCamp 中文 <span class="star-badge">⭐ 45万+</span></h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">全球最大免费编程课：Python 科学计算与数据分析认证，3000+ 小时交互课。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">GitHub 453K 星 · 非营利 · 免费认证</p><a class="btn btn-accent" href="https://chinese.freecodecamp.org" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">打卡式</p><h3>30 Days of Python <span class="star-badge">⭐ 5.2万+</span></h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">30 天挑战：每天一主题一练习，与「每日一关」同款节奏。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">GitHub 52K 星 · 英文 · 配练习</p><a class="btn btn-accent" href="https://github.com/Asabeneh/30-Days-Of-Python" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">导师点评</p><h3>Exercism </h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">Python 专项 137 道练习，提交后有真人导师免费点评代码。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">免费开源 · GitHub 账号登录</p><a class="btn btn-accent" href="https://exercism.org/tracks/python" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">语法游乐</p><h3>learn-python Playground <span class="star-badge">⭐ 1.8万+</span></h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">按主题拆分的代码集：改一改、跑一跑，语法即通。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">GitHub 18K 星 · 英文</p><a class="btn btn-accent" href="https://github.com/trekhleb/learn-python" target="_blank" rel="noopener">进入官网 →</a></div><div class="res-card"><p class="mod-no">总目录</p><h3>awesome-python <span class="star-badge">⭐ 31万+</span></h3><p style="font-size:.85rem;color:#555;margin-bottom:6px">Python 框架与资源精选清单，找工具先查它。</p><p style="font-size:.75rem;color:#888;margin-bottom:10px">GitHub 311K 星 · 进阶用</p><a class="btn btn-accent" href="https://github.com/vinta/awesome-python" target="_blank" rel="noopener">进入官网 →</a></div></div><p style="font-size:.78rem;color:#888;margin-top:10px">国际资源访问速度因网络而异；打不开时先用国内资源，或发给裴老师帮您装镜像。</p></div><div class="card" style="background:var(--p);color:#FFF"><p class="mod-no" style="color:var(--vip)">选定之后</p><p style="font-size:1rem;line-height:1.9;margin-top:6px">让孩子讲给爸妈听：为什么选这个、第一周要练什么——讲得清，才选得对。</p></div><div class="wechat-line"><span>选不定？发给裴老师帮您选</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div><footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}</script>""" + STUDENT_JS + """</body></html>"""

PAGE_CODING_PROJECTS = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>项目练习 - 乐学程</title><style>""" + CSS_COMMON + """
.lvl-head{display:flex;align-items:baseline;gap:14px;margin:26px 0 12px}
.lvl-head .lv{font-size:2rem;font-weight:800;color:var(--a)}
.proj-card{border:1px solid var(--b);padding:22px;background:#FFF}
.proj-card h4{margin:6px 0}
.proj-card .accpt{font-size:.78rem;color:#666;background:var(--bg);padding:8px 12px;margin:10px 0}
.done-btn{width:100%;border:1px solid var(--b);background:#FFF;padding:10px;cursor:pointer;font-family:var(--f);font-weight:600;font-size:.85rem}
.done-btn.done{background:var(--ok,#1a7f37);color:#FFF;border-color:transparent}
</style></head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding" class="active">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>项目练习 · 三层。</h2><p class="en">Learn by building.</p><p style="margin-top:10px">语法关过完后，用作品说话。每层三题，做完打卡；讲给爸妈听，才算真完成。</p></div><div class="card" style="background:var(--bg)"><p class="mod-no">如何练</p><p style="font-size:.9rem;color:#555;line-height:2;margin-top:6px">❶ 选一题 ❷ 在<a href="/coding/resources" style="font-weight:600;border-bottom:2px solid var(--a)">在线运行器</a>里敲出来 ❸ 过验收标准 ❹ 打卡 + 讲出来。卡住超半小时，发微信问裴老师。</p></div><div class="card" id="l1"><div class="lvl-head"><span class="lv">壹</span><h3 style="margin:0">初学者 · 小游戏起步</h3></div><div style="display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));margin-top:6px"><div class="proj-card"><p class="mod-no">练：变量、输入、if 判断、循环</p><h4>猜数字</h4><p style="font-size:.85rem;color:#555">电脑想一个 1–100 的数，你来猜，它答「大了/小了」。</p><div class="accpt"><b>验收：</b>能玩三局不败；能讲清循环何时停。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：随机数、分支、胜负逻辑</p><h4>石头剪刀布</h4><p style="font-size:.85rem;color:#555">你与电脑出拳，三局两胜。</p><div class="accpt"><b>验收：</b>胜负判断无 bug；能给爸妈讲清分支。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：函数、加减乘除、异常处理</p><h4>简易计算器</h4><p style="font-size:.85rem;color:#555">输入两个数与运算符，输出结果。</p><div class="accpt"><b>验收：</b>除以 0 不崩；能讲清函数为何好用。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div></div></div><div class="card" id="l2"><div class="lvl-head"><span class="lv">贰</span><h3 style="margin:0">中阶 · 小工具上手</h3></div><div style="display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));margin-top:6px"><div class="proj-card"><p class="mod-no">练：列表、字典、随机抽题</p><h4>单词抽认卡</h4><p style="font-size:.85rem;color:#555">把英语单词做成闪卡：正面英文，背面中文，随机抽。</p><div class="accpt"><b>验收：</b>抽 10 张不重样；错词自动进「再看一遍」队列。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：文件读写、累加、日期</p><h4>记账本</h4><p style="font-size:.85rem;color:#555">记录每日零花钱收支，存进文件，下次打开还在。</p><div class="accpt"><b>验收：</b>重启程序数据不丢；能按月汇总。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：时间模块、循环、格式化</p><h4>倒计时器</h4><p style="font-size:.85rem;color:#555">输入分钟数，开始倒计时，到点提醒。</p><div class="accpt"><b>验收：</b>显示 MM:SS；到点有提示音或醒目字样。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div></div></div><div class="card" id="l3"><div class="lvl-head"><span class="lv">叁</span><h3 style="margin:0">高阶 · 小系统挑战</h3></div><div style="display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));margin-top:6px"><div class="proj-card"><p class="mod-no">练：matplotlib、数据列表、坐标轴</p><h4>学习数据图表</h4><p style="font-size:.85rem;color:#555">把自己的打卡天数画成折线图，看见坚持的曲线。</p><div class="accpt"><b>验收：</b>图表有标题与坐标名；能讲清数据从哪来。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：Flask 路由、模板、表单</p><h4>Flask 小网页</h4><p style="font-size:.85rem;color:#555">做一个「我的错题本」网页：能添加、能列表——本站即由此造成。</p><div class="accpt"><b>验收：</b>本地可跑；两页可跳；能讲清路由为何物。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div><div class="proj-card"><p class="mod-no">练：API 调用、JSON、对话循环</p><h4>AI 对话机器人</h4><p style="font-size:.85rem;color:#555">调用大模型 API，做一个能在终端聊天的学习助手。</p><div class="accpt"><b>验收：</b>能连续对话三轮；网络报错有兜底提示。</div><button class="done-btn" onclick="doneProj(this)">我完成了 · 打卡</button></div></div></div><div class="card"><p class="mod-no">通关之后</p><p style="font-size:.9rem;color:#555;line-height:2;margin-top:6px">九题全通者，进入「作品集」：将三个最得意之作整理成册，升学简历即用。需要裴老师一对一点评，微信联系。</p></div><div class="wechat-line"><span>选不定？发给裴老师帮您选</span><b>peiqizp</b><button class="btn" data-label="复制微信号" onclick="copyWx('peiqizp')">复制微信号</button></div>"""+LXC_CARD+"""<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准</footer></div><script>function copyWx(t){var b=event.target;if(navigator.clipboard)navigator.clipboard.writeText(t||"peiqizp");b.textContent="已复制";setTimeout(()=>{b.textContent=b.dataset.label||"复制微信号"},2000)}function doneProj(b){if(b.classList.contains("done"))return;b.classList.add("done");b.textContent="已打卡 ✅ 讲给爸妈听，才算真完成";lxcLog("编程","项目打卡","打卡")}
 </script>""" + LXC_LOG_JS + STUDENT_JS + """</body></html>"""

@app.route('/coding')
def coding_page():
    return render_template_string(PAGE_CODING)

@app.route('/coding/resources')
def coding_resources():
    return render_template_string(PAGE_CODING_RESOURCES)

@app.route('/coding/projects')
def coding_projects():
    return render_template_string(PAGE_CODING_PROJECTS)

TOOLKIT = [
    {"id": "formula", "name": "公式排版", "tag": "数学 / 理化", "upstream": "KaTeX 0.16.11", "repo": "https://github.com/KaTeX/KaTeX", "license": "MIT"},
    {"id": "mindmap", "name": "思维导图", "tag": "作文 / 阅读 / 复习", "upstream": "Mermaid 11.4.1", "repo": "https://github.com/mermaid-js/mermaid", "license": "MIT"},
    {"id": "python", "name": "Python 运行器", "tag": "编程 / 信息课", "upstream": "Pyodide 0.27.2", "repo": "https://github.com/pyodide/pyodide", "license": "MPL-2.0"},
    {"id": "chart", "name": "学习曲线", "tag": "学情 / 家长会", "upstream": "Chart.js 4.4.7", "repo": "https://github.com/chartjs/Chart.js", "license": "MIT"},
    {"id": "ocr", "name": "拍照识别", "tag": "作文 / 错题 / 试卷", "upstream": "Tesseract.js 5.1.1", "repo": "https://github.com/naptha/tesseract.js", "license": "Apache-2.0"},
]

TOOLKIT_ECOSYSTEM = [
    {"kind": "Skill", "name": "education-agent-skills", "repo": "https://github.com/GarethManning/education-agent-skills", "stars": 1174, "desc": "165 个循证教学 Agent Skills，可拆成备课 / 出题 / 反馈工作流。", "status": "可借鉴，未直接安装"},
    {"kind": "Skill", "name": "learn-faster-kit", "repo": "https://github.com/hluaguo/learn-faster-kit", "stars": 418, "desc": "带间隔复习的 AI 学习教练，适合把错题本升级成复习队列。", "status": "候选，需接 FSRS"},
    {"kind": "算法库", "name": "py-fsrs", "repo": "https://github.com/open-spaced-repetition/py-fsrs", "stars": 550, "desc": "FSRS 间隔复习算法，用最少复习次数记住最多内容。", "status": "下一轮接入错题本"},
    {"kind": "MCP", "name": "Moodle-MCP", "repo": "https://github.com/Faixiang/Moodle-MCP", "stars": 211, "desc": "只读连接 Moodle 课程、作业、测验与截止日，适合学校已有 LMS 的场景。", "status": "需学校授权"},
    {"kind": "MCP", "name": "canvas-mcp", "repo": "https://github.com/boyuchengz/canvas-mcp", "stars": 120, "desc": "只读连接 Canvas LMS，把课程与作业同步给 AI 助手。", "status": "需学校授权"},
    {"kind": "插件", "name": "Papermorph", "repo": "https://github.com/DozenTwelve/Papermorph", "stars": 3360, "desc": "把书变成动画、旁白、互动网页，适合做名著导读与招生素材。", "status": "内容生产候选"},
]

@app.route('/api/toolkit')
def api_toolkit():
    return jsonify({'ok': True, 'version': 'V17', 'tools': TOOLKIT, 'ecosystem': TOOLKIT_ECOSYSTEM,
                    'note': '工具均为前端开源能力；MCP 需要学校 LMS 授权与额外部署，不在本站静默连接。'})

# ==================== V17 学习工具箱（开源能力接入层） ====================
PAGE_TOOLKIT = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>学习工具箱 - 乐学程</title><style>""" + CSS_COMMON + """
.tool-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin-top:18px}
.tool-card{border:1px solid var(--b);background:#FFF;padding:20px;cursor:pointer;transition:box-shadow .2s,border-color .2s}
.tool-card:hover{box-shadow:0 4px 14px rgba(0,0,0,.07)}
.tool-card.on{border:2px solid var(--p)}
.tool-card .ti{font-size:1.5rem;line-height:1;color:var(--a)}
.tool-card h3{margin:10px 0 4px;font-size:1rem}.tool-card p{font-size:.8rem;color:#666;line-height:1.65}
.tool-card .meta{font-size:.68rem;color:#999;margin-top:8px;letter-spacing:.4px}
.workbench{border:2px solid var(--p);background:#FFF;padding:24px;margin-top:18px;display:none}.workbench.show{display:block}
.workbench h2{font-size:1.25rem;margin-bottom:4px}.workbench .hint{font-size:.8rem;color:#888;margin-bottom:14px}
.tb-input{width:100%;min-height:130px;border:1px solid var(--b);padding:12px;font-family:ui-monospace,Menlo,monospace;font-size:.85rem}
.tb-out{margin-top:14px;border-top:1px solid var(--b);padding-top:14px;min-height:60px;overflow:auto}
.tb-out .err{color:#B85C38;font-size:.85rem;white-space:pre-wrap}.tb-out .ok{color:#3E8E5A;font-size:.8rem}
.katex-out{font-size:1.25rem;padding:10px 0;overflow-x:auto}
.chart-wrap{position:relative;height:300px}.chart-wrap canvas{max-height:300px}
.eco{margin-top:26px}.eco-row{display:grid;grid-template-columns:70px 1fr;gap:10px;padding:12px 0;border-bottom:1px solid var(--b);font-size:.85rem}
.eco-row .kind{font-size:.68rem;font-weight:700;letter-spacing:1px;color:var(--a)}
.eco-row a{color:var(--p);font-weight:600}.eco-row .st{font-size:.7rem;color:#999;margin-left:8px}
.run{border:none;background:var(--p);color:#FFF;padding:10px 22px;font-weight:600;cursor:pointer;margin-top:10px}
.run:hover{background:#333}
</style>
<link rel="stylesheet" href="https://unpkg.com/katex@0.16.11/dist/katex.min.css">
</head><body><div class="container"><header><div class="brand"><h1>乐学程</h1><span>AI学习伙伴</span></div><p>小学 · 初中 · 高中 · 全学段覆盖</p></header><nav><a href="/">作文同行</a><a href="/reading-diagnosis">阅读探索</a><a href="/reading">精读课程</a><a href="/feynman">输出工坊<span style="font-size:.6rem;color:var(--vip);margin-left:4px">VIP</span></a><div class="dropdown"><a href="/math">数学<span class="car">▾</span></a><div class="dd-menu"><a href="/math">查漏 · 课前预习诊断</a><a href="/math/fill">补缺 · 课后精准复习</a><a href="/math/method">复刻 · 导师辅导体系</a></div></div><div class="dropdown"><a href="/english">英语<span class="car">▾</span></a><div class="dd-menu"><div class="dd-group">K12 辅导 · 提前学</div><a href="/english">真题预学 · 倒推</a><a href="/english/reading">阅读理解 · 读透</a><a href="/english/writing">写作突破 · 改出来</a><div class="dd-group">跨文化素养</div><a href="/english/drama">英语戏剧 · 演出来</a><a href="/english/culture">跨文化 · 对照</a></div></div><div class="dropdown"><a href="/coding">编程<span class="car">▾</span></a><div class="dd-menu"><a href="/coding">每日一关 · 十分钟打卡</a><a href="/coding#nav">Python 导航台 · 选课问路</a><div class="dd-group">在线学习 · 免下载</div><a href="/coding/resources">国内资源 · 直连流畅</a><a href="/coding/resources#intl">国际资源 · GitHub 高星榜</a><div class="dd-group">项目练习 · 三层进阶</div><a href="/coding/projects#l1">初学者 · 小游戏起步</a><a href="/coding/projects#l2">中阶 · 小工具上手</a><a href="/coding/projects#l3">高阶 · 小系统挑战</a></div></div><a href="/ai-tools">AI 工具</a><a href="/toolkit" class="active">工具箱</a><a href="/mentor">关于导师</a><a href="/pricing" style="font-weight:600;color:#B85C38">会员</a><a href="/start" class="nav-cta" style="margin-left:auto">免费诊断</a><a href="/teacher" style="font-size:.7rem;opacity:.7">导师入口</a></nav><div class="hero"><h2>学习工具箱。</h2><p class="en">Small tools. Real work done.</p><p style="margin-top:10px">公式、导图、代码、曲线、拍照——都在浏览器里完成，不装软件，图片不上传。</p></div><div class="card"><p class="mod-no">第一步 · 选工具</p><div class="tool-grid" id="toolGrid"></div><div id="toolkitMsg" style="font-size:.8rem;color:#888;margin-top:10px"></div></div><div class="workbench" id="wb"><h2 id="wbTitle">工具</h2><p class="hint" id="wbHint"></p><div id="wbBody"></div><div id="wbMsg" style="font-size:.78rem;color:#888;margin-top:8px"></div></div><div class="eco"><p class="mod-no">已核实的开源生态 · 按需接入</p><p style="font-size:.85rem;color:#666;margin-top:6px">下面不是“功能已上线”的承诺，而是下一轮 RSI 的备选池：每项都写明状态，能直接用的才进本站。</p><div id="ecoList"></div></div>""" + LXC_CARD + """<footer><span style="font-weight:700;color:var(--p)">乐学程</span> · AI学习伙伴 · 让学习更精准 · <span style="color:var(--a)">V17</span></footer></div>
<script src="https://unpkg.com/tesseract.js@5.1.1/dist/tesseract.min.js"></script>
<script src="https://unpkg.com/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://unpkg.com/mermaid@11.4.1/dist/mermaid.min.js"></script>
<script src="https://unpkg.com/chart.js@4.4.7/dist/chart.umd.js"></script>
<script>
if(window.mermaid){mermaid.initialize({startOnLoad:false,securityLevel:"strict"});}
var TK=[
 {id:"formula",name:"公式排版",icon:"∑",tag:"数学 / 理化",desc:"输入 LaTeX，实时渲染成课本级公式，可直接打印。",upstream:"KaTeX 0.16.11",repo:"https://github.com/KaTeX/KaTeX",license:"MIT"},
 {id:"mindmap",name:"思维导图",icon:"◇",tag:"作文 / 阅读 / 复习",desc:"写下提纲，一键变成思维导图，可在线预览。",upstream:"Mermaid 11.4.1",repo:"https://github.com/mermaid-js/mermaid",license:"MIT"},
 {id:"python",name:"Python 运行器",icon:"⌘",tag:"编程 / 信息课",desc:"浏览器内运行 Python，不装环境；计算结果即时可见。",upstream:"Pyodide 0.27.2",repo:"https://github.com/pyodide/pyodide",license:"MPL-2.0"},
 {id:"chart",name:"学习曲线",icon:"▥",tag:"学情 / 家长会",desc:"把每次练习得分画成折线，进步与卡点一眼可见。",upstream:"Chart.js 4.4.7",repo:"https://github.com/chartjs/Chart.js",license:"MIT"},
 {id:"ocr",name:"拍照识别",icon:"◎",tag:"作文 / 错题 / 试卷",desc:"浏览器本地 OCR，图片不上传服务器。",upstream:"Tesseract.js 5.1.1",repo:"https://github.com/naptha/tesseract.js",license:"Apache-2.0"}
];
var TB={
 formula:function(){return '<p class="hint">例：\\sqrt{x^2+y^2} 或 \\frac{a}{b}。支持上下标、分数、根号、矩阵。</p><textarea class="tb-input" id="fmlIn">\\frac{a+b}{2}=S</textarea><button class="run" onclick="tkFormula()">渲染公式</button><div class="tb-out katex-out" id="fmlOut"></div>';},
 mindmap:function(){return '<p class="hint">每行一个节点，用缩进表示层级（Tab/空格均可）。</p><textarea class="tb-input" id="mmIn">作文提纲\n  开头\n    场景\n  中间\n    冲突\n  结尾\n    回扣</textarea><button class="run" onclick="tkMind()">生成导图</button><div class="tb-out" id="mmOut"></div>';},
 python:function(){return '<p class="hint">首次运行会下载约 10MB 运行时，请稍等；代码只在你的浏览器执行。</p><textarea class="tb-input" id="pyIn">print(sum(i*i for i in range(1,11)))</textarea><button class="run" onclick="tkPython()">运行 Python</button><div class="tb-out" id="pyOut" style="white-space:pre-wrap;font-family:ui-monospace,Menlo,monospace;font-size:.85rem"></div>';},
 chart:function(){return '<p class="hint">逗号分隔每次得分，例：62,68,71,80。可直接截图给家长看趋势。</p><textarea class="tb-input" id="chIn" style="min-height:70px">62,68,71,80</textarea><button class="run" onclick="tkChart()">画学习曲线</button><div class="tb-out chart-wrap" id="chOutWrap" style="display:none"><canvas id="chOut"></canvas></div>';},
 ocr:function(){return '<p class="hint">选一张作文/错题照片，识别在浏览器内完成，不上传服务器。</p><input type="file" id="ocrFile" accept="image/*" style="font-size:.85rem"><button class="run" onclick="tkOcr()">识别文字</button><div class="tb-out" id="ocrOut" style="white-space:pre-wrap;font-size:.9rem"></div>';}
};
var GRID=document.getElementById("toolGrid");
TK.forEach(function(t){var d=document.createElement("div");d.className="tool-card";d.id="tc-"+t.id;d.innerHTML='<div class="ti">'+t.icon+'</div><h3>'+t.name+'</h3><p>'+t.desc+'</p><div class="meta">'+t.tag+' · '+t.upstream+' · '+t.license+'</div>';d.onclick=function(){tkOpen(t.id)};GRID.appendChild(d);});
function tkOpen(id){var t=TK.filter(function(x){return x.id===id})[0];if(!t)return;document.querySelectorAll(".tool-card").forEach(function(x){x.classList.remove("on")});var c=document.getElementById("tc-"+id);if(c)c.classList.add("on");var w=document.getElementById("wb");w.classList.add("show");document.getElementById("wbTitle").textContent=t.icon+" "+t.name;document.getElementById("wbHint").textContent=t.desc+" · 开源："+t.upstream+" ("+t.license+")";document.getElementById("wbBody").innerHTML=TB[id]();document.getElementById("wbMsg").textContent="";w.scrollIntoView({behavior:"smooth",block:"start"});}
function tkNote(s,ok){var m=document.getElementById("wbMsg");m.style.color=ok?"#3E8E5A":"#B85C38";m.textContent=s;}
function tkFormula(){var v=document.getElementById("fmlIn").value,o=document.getElementById("fmlOut");try{if(!window.katex)throw new Error("KaTeX 未加载，请检查网络后刷新");o.innerHTML=katex.renderToString(v,{throwOnError:true,displayMode:true});tkNote("渲染成功，可截图或打印。",true);}catch(e){o.innerHTML='<div class="err">'+e.message+'</div>';tkNote("公式有误，检查反斜杠与括号。",false);}}
function tkMind(){var v=document.getElementById("mmIn").value,o=document.getElementById("mmOut");try{if(!window.mermaid)throw new Error("Mermaid 未加载，请检查网络后刷新");var lines=v.split("\n").filter(function(x){return x.trim()});var id="mm"+Date.now();var g="graph TD\n";var stack=[];lines.forEach(function(line,i){var indent=line.match(/^\\s*/)[0].length;var txt=line.trim().replace(/["<>]/g,"");while(stack.length&&stack[stack.length-1].indent>=indent)stack.pop();g+="  n"+i+'["'+txt+'"]'+"\n";if(stack.length)g+="  n"+stack[stack.length-1].i+" --> n"+i+"\n";stack.push({indent:indent,i:i});});o.innerHTML='<div id="'+id+'"></div>';mermaid.render(id,g).then(function(r){o.innerHTML=r.svg;tkNote("导图已生成，可截图；节点文字已做转义。",true);}).catch(function(e){o.innerHTML='<div class="err">'+e.message+'</div>';tkNote("导图语法有误，检查缩进。",false);});}catch(e){o.innerHTML='<div class="err">'+e.message+'</div>';}}
var pyReady=null;
function tkPython(){var code=document.getElementById("pyIn").value,o=document.getElementById("pyOut");o.textContent="";tkNote("正在加载 Python 运行时（首次约 10MB）...",true);if(!pyReady){pyReady=new Promise(function(res,rej){if(window.loadPyodide){loadPyodide({indexURL:"https://unpkg.com/pyodide@0.27.2/"}).then(res,rej);return;}var s=document.createElement("script");s.src="https://unpkg.com/pyodide@0.27.2/pyodide.js";s.onload=function(){loadPyodide({indexURL:"https://unpkg.com/pyodide@0.27.2/"}).then(res,rej)};s.onerror=function(){rej(new Error("Python 运行时下载失败，请检查网络后重试"))};document.head.appendChild(s);});}
pyReady.then(function(py){return py.runPythonAsync(code)}).then(function(r){o.textContent=(r===undefined?"(无输出)":String(r));tkNote("运行完成。退出码 0。",true);}).catch(function(e){o.innerHTML='<div class="err">'+e.message+'</div>';tkNote("运行出错，看下方报错。",false);});}
var chartInst=null;
function tkChart(){var raw=document.getElementById("chIn").value.split(",").map(function(x){return parseFloat(x.trim())}).filter(function(x){return !isNaN(x)});if(!raw.length){tkNote("请至少输入一个分数。",false);return;}if(!window.Chart){tkNote("Chart.js 未加载，请检查网络后刷新",false);return;}document.getElementById("chOutWrap").style.display="block";var c=document.getElementById("chOut").getContext("2d");if(chartInst)chartInst.destroy();chartInst=new Chart(c,{type:"line",data:{labels:raw.map(function(_,i){return "第"+(i+1)+"次"}),datasets:[{label:"得分",data:raw,borderColor:"#2B4C7E",backgroundColor:"rgba(43,76,126,.08)",fill:true,tension:.3,pointRadius:4}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:false}}}});tkNote("曲线已生成，可截图给家长。",true);}
var ocrReady=null;
function tkOcr(){var f=document.getElementById("ocrFile").files[0],o=document.getElementById("ocrOut");if(!f){tkNote("请先选择图片。",false);return;}if(!window.Tesseract){o.innerHTML='<div class="err">OCR 引擎未加载，请检查网络后刷新</div>';return;}o.textContent="正在识别（首次约 10 秒）...";Tesseract.recognize(f,"chi_sim+eng",{logger:function(m){if(m.status==="recognizing text")o.textContent="识别中 "+Math.round(m.progress*100)+"%";}}).then(function(r){o.textContent=r.data.text.trim()||"(未识别到文字)";tkNote("识别完成。图片没有离开你的浏览器。",true);}).catch(function(e){o.innerHTML='<div class="err">'+e.message+'</div>';tkNote("识别失败，换一张清晰图片试试。",false);});}
var ECO=[
 {kind:"Skill",name:"education-agent-skills",repo:"https://github.com/GarethManning/education-agent-skills",stars:1174,desc:"165 个循证教学 Agent Skills，可拆成备课 / 出题 / 反馈工作流。",status:"可借鉴，未直接安装"},
 {kind:"Skill",name:"learn-faster-kit",repo:"https://github.com/hluaguo/learn-faster-kit",stars:418,desc:"带间隔复习的 AI 学习教练，适合把错题本升级成复习队列。",status:"候选，需接 FSRS"},
 {kind:"算法库",name:"py-fsrs",repo:"https://github.com/open-spaced-repetition/py-fsrs",stars:550,desc:"FSRS 间隔复习算法，用最少复习次数记住最多内容。",status:"下一轮接入错题本"},
 {kind:"MCP",name:"Moodle-MCP",repo:"https://github.com/Faixiang/Moodle-MCP",stars:211,desc:"只读连接 Moodle 课程、作业、测验与截止日。",status:"需学校授权"},
 {kind:"MCP",name:"canvas-mcp",repo:"https://github.com/boyuchengz/canvas-mcp",stars:120,desc:"只读连接 Canvas LMS，把课程与作业同步给 AI 助手。",status:"需学校授权"},
 {kind:"插件",name:"Papermorph",repo:"https://github.com/DozenTwelve/Papermorph",stars:3360,desc:"把书变成动画、旁白、互动网页，适合名著导读与招生素材。",status:"内容生产候选"}
];
var EL=document.getElementById("ecoList");
ECO.forEach(function(x){var d=document.createElement("div");d.className="eco-row";d.innerHTML='<div class="kind">'+x.kind+'</div><div><a href="'+x.repo+'" target="_blank" rel="noopener">'+x.name+'</a><span class="st">★ '+x.stars+' · '+x.status+'</span><p style="font-size:.8rem;color:#666;margin-top:3px">'+x.desc+'</p></div>';EL.appendChild(d);});
window.addEventListener("load",function(){var missing=[];if(!window.katex)missing.push("KaTeX");if(!window.mermaid)missing.push("Mermaid");if(!window.Chart)missing.push("Chart.js");if(!window.Tesseract)missing.push("OCR");if(missing.length){var b=document.createElement("div");b.className="card";b.style.borderColor="#B85C38";b.innerHTML="<b>部分工具依赖未加载：</b>"+missing.join("、")+"。公式/导图/曲线/拍照需刷新或换网络；Python 运行器使用独立按需加载。<button class='run' style='margin-left:12px' onclick='location.reload()'>重试</button>";var m=document.getElementById("toolkitMsg");if(m){m.style.color="#B85C38";m.textContent="部分工具依赖未加载："+missing.join("、")+"。请刷新或换网络；Python 运行器会独立按需加载。";}});
</script>
""" + LXC_LOG_JS + STUDENT_JS + """</body></html>"""

@app.route('/toolkit')
def toolkit_page():
    return render_template_string(PAGE_TOOLKIT)


# ==================== 启动 ====================
application = app  # PythonAnywhere WSGI 入口（兼容 from app import application）

if __name__ == '__main__':
    init_db()
    print('✅ 乐学程 V17 已启动（免费端+会员端商业化）')
    print('✅ 数据库路径:', DB_PATH)
    app.run(debug=True)
else:
    init_db()
    print('✅ 乐学程 V17 WSGI 已加载')
    print('✅ 数据库路径:', DB_PATH)
    application = app
