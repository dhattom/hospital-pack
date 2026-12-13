--!strict
-- Opens and closes every door of the hospital.
-- Automatic glass doors open when a character gets close. The others have a ProximityPrompt.
-- From your own scripts: set the "Open" attribute of a door model to true or false. Doors with the same "Group" move together.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ProximityPromptService = game:GetService("ProximityPromptService")

local TIME = 0.6 -- seconds to open or close
local SENSOR = 11 -- studs, automatic doors
local HOLD = 1.5 -- seconds an automatic door stays open after the last person leaves

type Door = { model: Model, closed: CFrame, open: CFrame, at: number, goal: number, parts: { BasePart }, prompts: { ProximityPrompt } }
type Sensor = { doors: { Door }, center: Vector3, last: number }
local groups: { [string]: { Door } } = {}
local sensors: { Sensor } = {}
local moving: { [Door]: boolean } = {}

local function setOpen(door: Door, open: boolean)
	door.goal = open and 1 or 0
	moving[door] = true
	for _, p in door.parts do
		p.CanCollide = false -- never traps a character while it moves
	end
	for _, prompt in door.prompts do
		prompt.ActionText = open and "Close" or "Open"
	end
end

for _, model in script.Parent:GetDescendants() do
	if not (model:IsA("Model") and model:GetAttribute("DoorMode")) then
		continue
	end
	local base = model:GetPivot()
	local door: Door = {
		model = model,
		closed = base * model:GetAttribute("ClosedOffset") :: CFrame,
		open = base * model:GetAttribute("OpenOffset") :: CFrame,
		at = model:GetAttribute("Open") and 1 or 0,
		goal = model:GetAttribute("Open") and 1 or 0,
		parts = {},
		prompts = {},
	}
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") and p.CanCollide then
			table.insert(door.parts, p)
		elseif p:IsA("ProximityPrompt") then
			table.insert(door.prompts, p)
			p.ActionText = door.goal == 1 and "Close" or "Open"
		end
	end
	model:PivotTo(door.goal == 1 and door.open or door.closed)
	local id = model:GetAttribute("Group") :: string
	groups[id] = groups[id] or {}
	table.insert(groups[id], door)
	model:GetAttributeChangedSignal("Open"):Connect(function()
		local open = model:GetAttribute("Open") == true
		setOpen(door, open)
		for _, other in groups[id] do
			if other ~= door and other.model:GetAttribute("Open") ~= open then
				other.model:SetAttribute("Open", open)
			end
		end
	end)
end

for _, doors in groups do
	if doors[1].model:GetAttribute("DoorMode") == "Auto" then
		local sum = Vector3.zero
		for _, d in doors do
			sum += d.closed.Position
		end
		table.insert(sensors, { doors = doors, center = sum / #doors, last = -math.huge })
	end
end

ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local model = prompt:FindFirstAncestorWhichIsA("Model")
	if model and model:GetAttribute("DoorMode") == "Prompt" and model:IsDescendantOf(script.Parent) then
		model:SetAttribute("Open", not model:GetAttribute("Open"))
	end
end)

RunService.Heartbeat:Connect(function(dt)
	for door in moving do
		local step = dt / TIME
		door.at = door.goal > door.at and math.min(door.goal, door.at + step) or math.max(door.goal, door.at - step)
		door.model:PivotTo(door.closed:Lerp(door.open, door.at * door.at * (3 - 2 * door.at)))
		if door.at == door.goal then
			moving[door] = nil
			for _, p in door.parts do
				p.CanCollide = true
			end
		end
	end
end)

while true do
	task.wait(0.15)
	for _, sensor in sensors do
		for _, player in Players:GetPlayers() do
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root and (root.Position - sensor.center).Magnitude < SENSOR then
				sensor.last = os.clock()
			end
		end
		local open = os.clock() - sensor.last < HOLD
		if sensor.doors[1].model:GetAttribute("Open") ~= open then
			sensor.doors[1].model:SetAttribute("Open", open)
		end
	end
end
