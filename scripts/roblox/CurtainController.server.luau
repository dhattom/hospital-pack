--!strict
-- Opens and closes the privacy curtains. From your own scripts: set the "Closed" attribute of a curtain model to true or false.
local RunService = game:GetService("RunService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TIME = 1.4 -- seconds
local hospital = script.Parent :: Model

local function ease(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

for _, curtain in script.Parent:GetDescendants() do
	if not (curtain:IsA("Model") and curtain:GetAttribute("Closed") ~= nil) then
		continue
	end
	local panels = curtain:GetChildren() :: { any }
	local at, run = 0, 0
	local prompt = curtain:FindFirstChildWhichIsA("ProximityPrompt", true)
	curtain:GetAttributeChangedSignal("Closed"):Connect(function()
		local goal = curtain:GetAttribute("Closed") and 1 or 0
		run += 1
		local id = run
		if prompt then
			prompt.ActionText = goal == 1 and "Open" or "Close"
		end
		while at ~= goal and id == run do
			local step = RunService.Heartbeat:Wait() / TIME
			at = goal > at and math.min(goal, at + step) or math.max(goal, at - step)
			for _, p in panels do -- each panel moves during its own part of the animation
				local from, to = p:GetAttribute("From"), p:GetAttribute("To")
				local t = ease((at - from) / (to - from))
				p.CFrame = hospital:GetPivot() * p:GetAttribute("OpenCFrame"):Lerp(p:GetAttribute("ClosedCFrame"), t)
				p.Size = p:GetAttribute("OpenSize"):Lerp(p:GetAttribute("ClosedSize"), t)
				p.Transparency = (t == 0 and p:GetAttribute("HideOpen")) and 1 or 0
			end
		end
	end)
end

ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local curtain = prompt:FindFirstAncestorWhichIsA("Model")
	if curtain and curtain:GetAttribute("Closed") ~= nil and curtain:IsDescendantOf(script.Parent) then
		curtain:SetAttribute("Closed", not curtain:GetAttribute("Closed"))
	end
end)
