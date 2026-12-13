--!strict
-- Optional. Applies the lighting used in the product images when the game starts.
-- It is off by default so it does not change your game: turn on "Enabled" to use it, or copy the values to Lighting.
local Lighting = game:GetService("Lighting")
Lighting.ClockTime = 10
Lighting.GeographicLatitude = -38
Lighting.Brightness = 2.4
Lighting.ExposureCompensation = 0
Lighting.Ambient = Color3.fromRGB(176, 173, 167)
Lighting.OutdoorAmbient = Color3.fromRGB(140, 144, 150)
Lighting.EnvironmentDiffuseScale = 0.1
Lighting.EnvironmentSpecularScale = 0.4
