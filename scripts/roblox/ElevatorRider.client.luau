--!strict
-- Goes with ElevatorController: keeps the elevator car solid for the character of the player on this device.
local player = game:GetService("Players").LocalPlayer

local function solid(d: Instance)
	if d:IsA("NoCollisionConstraint") and d.Name == "ElevatorRider" then
		d.Enabled = false
	end
end
local function watch(character: Model)
	character.DescendantAdded:Connect(solid)
	for _, d in character:GetDescendants() do
		solid(d)
	end
end

player.CharacterAdded:Connect(watch)
if player.Character then
	watch(player.Character)
end
