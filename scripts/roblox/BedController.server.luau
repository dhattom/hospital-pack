--!strict
-- Moves the hospital beds. From your own scripts, set these attributes of a HospitalBed model:
-- "Back" (backrest angle, 0 to 60) and "Raised" (true or false).
local RunService = game:GetService("RunService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local LIFT = 0.6 -- studs
local LIFT_SPEED, BACK_SPEED = 0.4, 25 -- studs and degrees per second
local NEXT = { [0] = 30, [30] = 60, [60] = 0 }

local function approach(a: number, b: number, step: number): number
	return b > a and math.min(b, a + step) or math.max(b, a - step)
end

for _, bed in script.Parent:GetDescendants() do
	if not (bed:IsA("Model") and bed.Name == "HospitalBed") then
		continue
	end
	local deck, back = bed.Deck :: Model, bed.Back :: Model
	local deck0 = deck:GetPivot()
	local angle, height = bed:GetAttribute("Back") :: number, 0
	local hinge0 = back:GetPivot() * CFrame.Angles(math.rad(angle), 0, 0) -- backrest lying flat
	local busy = false
	local function move()
		if busy then
			return
		end
		busy = true
		while true do
			local a, h = math.clamp(bed:GetAttribute("Back") :: number, 0, 60), bed:GetAttribute("Raised") and LIFT or 0
			if a == angle and h == height then
				break
			end
			local dt = RunService.Heartbeat:Wait()
			angle, height = approach(angle, a, BACK_SPEED * dt), approach(height, h, LIFT_SPEED * dt)
			deck:PivotTo(deck0 + Vector3.yAxis * height)
			back:PivotTo((hinge0 + Vector3.yAxis * height) * CFrame.Angles(math.rad(-angle), 0, 0))
		end
		busy = false
	end
	bed:GetAttributeChangedSignal("Back"):Connect(move)
	bed:GetAttributeChangedSignal("Raised"):Connect(function()
		bed.Deck.atlas.Controls.Height.ActionText = bed:GetAttribute("Raised") and "Lower bed" or "Raise bed"
		move()
	end)
end

ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local bed = prompt:FindFirstAncestor("HospitalBed")
	if not bed or not bed:IsDescendantOf(script.Parent) then
		return
	end
	if prompt.Name == "Back" then
		bed:SetAttribute("Back", NEXT[bed:GetAttribute("Back")] or 0)
	elseif prompt.Name == "Height" then
		bed:SetAttribute("Raised", not bed:GetAttribute("Raised"))
	end
end)
