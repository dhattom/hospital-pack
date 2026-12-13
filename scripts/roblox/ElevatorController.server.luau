--!strict
-- Runs the elevator. Call it from the button on each floor, or pick a floor on the panel inside the car.
-- From your own scripts: workspace.Hospital.Elevator:SetAttribute("Call", 1, 2 or 3).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ProximityPromptService = game:GetService("ProximityPromptService")

local DOOR_TIME = 0.9 -- seconds
local STAY = 4 -- seconds the doors stay open before leaving for another floor

local hospital = script.Parent :: Model
local elevator = hospital:WaitForChild("Elevator")
local car = elevator.Car
local floorPart = car.Floor :: BasePart
local gate = car.Gate :: BasePart
local slider = elevator.Shaft.Slider :: PrismaticConstraint
local heights = { 0, 14, 28 }

local leaves: { { Model } } = { {}, {}, {} }
for _, m in script.Parent:GetDescendants() do
	if m:IsA("Model") and m:GetAttribute("ElevatorDoor") then
		table.insert(leaves[m:GetAttribute("ElevatorDoor") :: number], m)
	end
end
floorPart:SetNetworkOwner(nil)

-- Each player moves their own character, so the server sees it a moment late. Going up, the floor would run into that
-- late copy and get stuck on it. On the server the car ignores characters; ElevatorRider keeps it solid for each player.
local function ignore(part: Instance)
	if part:IsA("BasePart") and not part:FindFirstAncestorWhichIsA("Accoutrement") then
		for _, p in car:GetDescendants() do
			if p:IsA("BasePart") and (p.CanCollide or p == gate) then
				local pair = Instance.new("NoCollisionConstraint")
				pair.Name = "ElevatorRider"
				pair.Part0, pair.Part1 = p, part
				pair.Parent = part
			end
		end
	end
end
local function rider(character: Model)
	character.DescendantAdded:Connect(ignore)
	for _, d in character:GetDescendants() do
		ignore(d)
	end
end
local function joined(player: Player)
	player.CharacterAdded:Connect(rider)
	if player.Character then
		rider(player.Character)
	end
end
if workspace.AuthorityMode ~= Enum.AuthorityMode.Server then -- with Server Authority there is no late copy
	Players.PlayerAdded:Connect(joined)
	for _, player in Players:GetPlayers() do
		joined(player)
	end
end

local current, opened = 1, true
local calls: { number } = {}

local function doors(open: boolean)
	if opened == open then
		return
	end
	opened = open
	local from = {}
	for _, m in leaves[current] do
		from[m] = m:GetPivot()
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.CanCollide = false
			end
		end
	end
	gate.CanCollide = not open
	local t = 0
	while t < 1 do
		t = math.min(1, t + RunService.Heartbeat:Wait() / DOOR_TIME)
		for m, cf in from do
			local goal = hospital:GetPivot() * (m:GetAttribute(open and "OpenCFrame" or "ClosedCFrame") :: CFrame)
			m:PivotTo(cf:Lerp(goal, t * t * (3 - 2 * t)))
		end
	end
	for m in from do
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.CanCollide = true
			end
		end
	end
end

local function doorwayBusy(): boolean
	local box = elevator.Shaft.Doorway :: BasePart
	for _, p in workspace:GetPartBoundsInBox(box.CFrame + Vector3.yAxis * heights[current], box.Size) do
		local character = p:FindFirstAncestorWhichIsA("Model")
		if character and character:FindFirstChildWhichIsA("Humanoid") then
			return true
		end
	end
	return false
end

local function call(floor: number)
	if heights[floor] and not table.find(calls, floor) then
		table.insert(calls, floor)
	end
end

elevator:GetAttributeChangedSignal("Call"):Connect(function()
	local floor = elevator:GetAttribute("Call")
	if typeof(floor) == "number" and floor > 0 then
		call(floor)
		elevator:SetAttribute("Call", 0)
	end
end)
ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local floor = prompt:GetAttribute("ElevatorFloor")
	if floor and prompt:IsDescendantOf(script.Parent) then
		call(floor :: number)
	end
end)

local since = os.clock()
while true do
	local floor = table.remove(calls, 1)
	if not floor then
		task.wait(0.1)
		continue
	end
	if floor ~= current then
		while os.clock() - since < STAY or doorwayBusy() do
			task.wait(0.1)
		end
		doors(false)
		slider.TargetPosition = heights[floor]
		local goal = elevator.Shaft.Base.Position.Y + heights[floor]
		local start = os.clock()
		while math.abs(floorPart.Position.Y - goal) > 0.03 and os.clock() - start < 15 do
			task.wait()
		end
		current = floor
		elevator:SetAttribute("Floor", floor)
		task.wait(0.3)
		opened = false
	end
	doors(true)
	since = os.clock()
end
