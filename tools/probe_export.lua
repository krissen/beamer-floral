-- Internal probe for measure_export.py: run render_animation.lua unchanged, with
-- garbage-collector settings, the Form deflate cache on or off, and a heap log.
-- Usage: texlua probe_export.lua <worker> <options> <log> <worker arguments...>
-- options is a comma list: pause=N, stepmul=N, collect=N (full collect before
-- every Nth sample), nocache, trace (process memory too; slow), live (a full collect
-- before each reading, which changes the run), default (the worker as it is).
-- pause and stepmul replace the worker's own setting for the whole run.
local worker,options,log_path=arg[1],arg[2],arg[3]
local opt={}
for item in options:gmatch('[^,]+') do
  local k,v=item:match('^(%w+)=(%d+)$')
  k=k or item
  assert(({pause=1,stepmul=1,collect=1,nocache=1,trace=1,vmmap=1,live=1,default=1})[k],'unknown option '..item)
  opt[k]=tonumber(v) or true
end
if opt.pause then collectgarbage('setpause',opt.pause) end
if opt.stepmul then collectgarbage('setstepmul',opt.stepmul) end
-- The worker sets the collector itself; ignore that for a setting named in options.
local gc=collectgarbage
function collectgarbage(what,...)
  if (what=='setpause' and opt.pause) or (what=='setstepmul' and opt.stepmul) then return end
  return gc(what,...)
end
local out={}
for i=4,#arg do out[i-3]=arg[i] end
arg=out
package.path=arg[1]..'/?.lua;'..package.path
local Pdf=require('flora.pdfout')
local log=assert(io.open(log_path,'w'))
local function heap() if opt.live then collectgarbage() end; return collectgarbage('count')/1024 end
local function process()
  local p=io.popen('ps -o rss= -p $PPID'); local v=p:read('n'); p:close(); return v/1024
end
local ignore=setmetatable({},{__newindex=function() end})
local write,samples=Pdf.write,0
local cycles=0
local function sentinel() setmetatable({},{__gc=function() cycles=cycles+1; sentinel() end}) end
sentinel()
log:write('sample\tbefore_mib\tafter_mib\tcycles\tcpu_s\tcached_mib\tsource_mib\trss_mib\n')
Pdf.write=function(path,pt,...)
  samples=samples+1
  if opt.nocache then for _,f in ipairs(pt.xobjects or {}) do f.pdf_stream=ignore end end
  if opt.collect and samples%opt.collect==0 then collectgarbage() end
  local before=heap()
  write(path,pt,...)
  local after=heap()
  if opt.vmmap and samples==opt.vmmap then
    local p=io.popen('vmmap -summary $PPID'); local f=assert(io.open(log_path..'.vmmap','w'))
    f:write(string.format('lua heap %.1f MiB\n',after),p:read('a')); f:close(); p:close()
  end
  local cached,source=0,0
  for _,f in ipairs(pt.xobjects or {}) do
    source=source+#f.body
    cached=cached+#(f.pdf_stream and f.pdf_stream.deflated or '')
  end
  log:write(string.format('%d\t%.1f\t%.1f\t%d\t%.2f\t%.2f\t%.2f\t%s\n',samples,before,after,cycles,os.clock(),
    cached/2^20,source/2^20,opt.trace and string.format('%.1f',process()) or '-'))
end
dofile(worker)
log:close()
