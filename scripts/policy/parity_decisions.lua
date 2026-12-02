-- Learned policy: score recorded decisions with the policy seat's own scoring path (policy.lua P.score_all,
-- which recorder.lua apply_policy calls), for scripts/policy/composite.py's parity check.
--   lua scripts/policy/parity_decisions.lua <repo root> <model dir or model.lua> <decisions.lua>
-- Prints one line per decision: each candidate's score ("%.17g"), or "nil" when it is filtered out.
local root, model_path, rows_path = arg[1], arg[2], arg[3]
local P = dofile(root .. "/scripts/bot_match/policy.lua")
local m = P.load(model_path)
for _, dec in ipairs(dofile(rows_path)) do
    local s = P.score_all(m, dec.cands, dec.d)
    local t = {}
    for k = 1, #dec.cands do
        t[k] = s[k] and string.format("%.17g", s[k]) or "nil"
    end
    io.stdout:write(table.concat(t, " "), "\n")
end
