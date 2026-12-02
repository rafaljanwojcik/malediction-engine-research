-- Learned policy, stage 1: score candidate rows with the Lua evaluator (train.py's parity check).
--   lua scripts/policy/parity.lua <repo root> <model.lua> <rows.lua>
-- Prints one score per row ("%.17g"), in order.
local root, model_path, rows_path = arg[1], arg[2], arg[3]
local P = dofile(root .. "/scripts/bot_match/policy.lua")
local m = P.load(model_path)
local rows = dofile(rows_path)
local out = {}
for i, r in ipairs(rows) do
    out[i] = string.format("%.17g", P.score(m, r.f, r.d))
end
io.stdout:write(table.concat(out, "\n"), "\n")
