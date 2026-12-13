-- Monta o hospital a partir dos dados gerados por scripts/make_place.py. Uso (modo de edição): require(ServerStorage.Build)()
local SS = game:GetService("ServerStorage")
local Http = game:GetService("HttpService")
local COLOR, ROUGH, METAL, DECALS = "rbxassetid://127196920614523", "rbxassetid://127251119488788", "rbxassetid://136451122345031", "rbxassetid://111019882102218"
local LOTS = { 97280718256944, 103427136564542, 106927726642160, 101277428433911 }
local rgb, Mt = Color3.fromRGB, Enum.Material
local MATS = { -- cor, material, transparência, reflexo
	paint = { rgb(233, 229, 219), Mt.SmoothPlastic }, accent = { rgb(22, 98, 108), Mt.SmoothPlastic }, skirt = { rgb(92, 100, 103), Mt.SmoothPlastic },
	frame = { rgb(70, 76, 80), Mt.Metal }, metal = { rgb(70, 76, 80), Mt.Metal }, steel = { rgb(190, 193, 195), Mt.Metal }, red = { rgb(178, 40, 34), Mt.SmoothPlastic },
	stone = { rgb(214, 212, 205), Mt.SmoothPlastic }, concrete = { rgb(168, 168, 163), Mt.Concrete }, wood = { rgb(196, 156, 112), Mt.Wood },
	glass = { rgb(225, 240, 240), Mt.Glass, 0.75 }, light = { rgb(255, 250, 240), Mt.Neon }, blind = { rgb(226, 222, 210), Mt.Fabric },
	vinyl = { rgb(190, 193, 192), Mt.SmoothPlastic, 0, 0.04 }, lobby = { rgb(206, 198, 184), Mt.SmoothPlastic, 0, 0.06 }, plank = { rgb(176, 134, 94), Mt.WoodPlanks },
	tile_f = { rgb(150, 160, 162), Mt.CeramicTiles }, tile_w = { rgb(236, 238, 235), Mt.CeramicTiles }, ceil = { rgb(238, 238, 234), Mt.SmoothPlastic },
	brick = { rgb(196, 172, 142), Mt.Brick }, asphalt = { rgb(84, 86, 88), Mt.Asphalt }, grass = { rgb(106, 134, 78), Mt.Grass },
	walk = { rgb(186, 183, 175), Mt.Concrete }, roof = { rgb(196, 197, 194), Mt.Concrete }, pad = { rgb(92, 97, 100), Mt.Concrete },
	line = { rgb(236, 236, 230), Mt.SmoothPlastic }, yline = { rgb(226, 180, 60), Mt.SmoothPlastic },
}
local CF = Enum.CollisionFidelity
local FIDELITY = { box = CF.Box, hull = CF.Hull, precise = CF.PreciseConvexDecomposition }

local function folder(name, parent)
	local f = parent:FindFirstChild(name)
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = parent
	end
	return f
end

local function prompt(parent, object, action, key, button)
	local pp = Instance.new("ProximityPrompt")
	pp.ObjectText, pp.ActionText, pp.MaxActivationDistance, pp.RequiresLineOfSight = object, action, 6, false
	pp.KeyboardKeyCode, pp.GamepadKeyCode = key or Enum.KeyCode.E, button or Enum.KeyCode.ButtonX
	pp.Parent = parent
	return pp
end

-- cabine solta presa a um trilho (PrismaticConstraint): a física leva o personagem junto
local function elevator(root, template)
	local e = folder("Elevator", root)
	e:SetAttribute("Floor", 1)
	e:SetAttribute("Call", 0)
	local origin = CFrame.new(-112.75, 0, 58.7)
	local function block(name, parent, size, at, solid)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame = name, size, origin * CFrame.new(at)
		p.Transparency, p.CastShadow, p.CanTouch, p.CanCollide, p.CanQuery = 1, false, false, solid, solid
		p.Parent = parent
		return p
	end
	local shaft = folder("Shaft", e)
	local base = block("Base", shaft, Vector3.new(1, 0.1, 1), Vector3.new(0, 0.07, 0), false)
	local doorway = block("Doorway", shaft, Vector3.new(4.6, 7, 2.2), Vector3.new(0, 4, -6.2), false)
	base.Anchored, doorway.Anchored = true, true

	local car = Instance.new("Model")
	car.Name = "Car"
	local floor = block("Floor", car, Vector3.new(8.4, 0.1, 12.2), Vector3.new(0, 0.07, 0), true)
	block("Gate", car, Vector3.new(4.6, 8, 0.12), Vector3.new(0, 4.1, -6.04), false)
	local panel = block("Panel", car, Vector3.new(0.5, 0.5, 0.5), Vector3.new(0, 4.4, 0.4), false) -- no meio da cabine, para o aviso não aparecer no hall
	for i, label in { "Floor 1", "Floor 2", "Roof" } do
		local pp = prompt(panel, "Elevator", label, ({ Enum.KeyCode.E, Enum.KeyCode.R, Enum.KeyCode.T })[i], ({ Enum.KeyCode.ButtonX, Enum.KeyCode.ButtonY, Enum.KeyCode.ButtonB })[i])
		pp.Name, pp.MaxActivationDistance, pp.UIOffset, pp.RequiresLineOfSight = label, 6.2, Vector2.new(0, 80 * (2 - i)), false
		pp:SetAttribute("ElevatorFloor", i)
	end
	for _, p in template:Clone():GetChildren() do
		if p:IsA("BasePart") then
			p.CFrame = origin * p.CFrame
			p.Anchored, p.Parent = false, car -- paredes e teto com colisão própria (precisa): a câmera fica dentro da cabine
		end
	end
	for _, p in car:GetChildren() do
		if p ~= floor then
			p.Massless = true
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1, w.Parent = floor, p, p
		end
	end
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Axis, b.Axis = Vector3.yAxis, Vector3.yAxis
	a.Parent, b.Parent = base, floor
	local c = Instance.new("PrismaticConstraint")
	c.Name, c.Attachment0, c.Attachment1 = "Slider", a, b
	c.ActuatorType, c.TargetPosition, c.Speed, c.ServoMaxForce, c.LinearResponsiveness = Enum.ActuatorType.Servo, 0, 7, 1e7, 45
	c.Parent = shaft
	car.PrimaryPart, car.Parent = floor, e
end

local function skin(p, kind)
	p.Anchored, p.CanTouch = true, false
	p.Color, p.Material = Color3.new(1, 1, 1), Mt.SmoothPlastic
	if kind == "light" then
		p.Material, p.Color, p.CastShadow = Mt.Neon, rgb(255, 250, 240), false
	elseif kind == "glass" then
		p.Material, p.Transparency, p.Color, p.CastShadow = Mt.Glass, 0.75, rgb(225, 240, 240), false
	else
		local s = Instance.new("SurfaceAppearance")
		s.ColorMap = kind == "atlas" and COLOR or DECALS
		if kind == "atlas" then
			s.RoughnessMap, s.MetalnessMap = ROUGH, METAL
		end
		s.Parent = p
	end
end

return function()
	local data = {}
	for _, n in { "pieces", "blocks", "items", "curtains" } do
		local t = {}
		local f = SS.Data[n]
		for i = 1, #f:GetChildren() do
			t[i] = f[tostring(i)].Value
		end
		data[n] = Http:JSONDecode(table.concat(t))
	end
	local old = workspace:FindFirstChild("Hospital")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model") -- pivô na origem: elevador e cortinas usam a posição dele, então o prédio pode ser movido inteiro
	root.Name, root.WorldPivot, root.Parent = "Hospital", CFrame.new(), workspace

	-- malhas
	local mesh, problems = {}, {}
	for _, id in LOTS do
		for _, d in game:GetService("InsertService"):LoadAsset(id):GetDescendants() do
			if d:IsA("MeshPart") then
				mesh[d.Name] = d
			end
		end
	end
	local templates = {}
	for name, info in data.pieces do
		local m = Instance.new("Model")
		m.Name = name
		for _, q in info.parts do -- nome, parte, centro (studs do Roblox), tamanho
			local src = mesh[q[1]]
			if not src then
				table.insert(problems, "sem malha: " .. q[1])
				continue
			end
			local solid = q[2] == "atlas" and info.col ~= "none" and info.col ~= "post"
			local p = game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(src.MeshId), { -- trocar CollisionFidelity depois de criada não pega
				CollisionFidelity = solid and FIDELITY[info.col] or CF.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
			if (p.Size - Vector3.new(q[4][1], q[4][2], q[4][3])).Magnitude > 0.02 then
				table.insert(problems, "medida: " .. q[1])
			end
			p.Name = q[2]
			skin(p, q[2])
			p.CFrame = CFrame.new(q[3][1], q[3][2], q[3][3])
			p.CanCollide, p.CanQuery = solid, solid
			if info.flat then
				p.CastShadow = false
			end
			if q[2] == "light" and info.lamp then
				local l = Instance.new("PointLight")
				l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = info.lamp, 1, rgb(255, 236, 205), false, p
			end
			p.Parent = m
		end
		if info.col == "post" then -- só o tronco ou o poste segura o personagem
			local c = Instance.new("Part")
			c.Name, c.Size, c.CFrame = "Collision", Vector3.new(info.post[1], info.post[2], info.post[1]), CFrame.new(0, info.post[2] / 2, 0)
			c.Anchored, c.Transparency, c.CastShadow, c.CanTouch = true, 1, false, false
			c.Parent = m
		end
		m.WorldPivot = CFrame.new()
		templates[name] = m
	end
	task.wait()

	for i, b in data.blocks do -- andar, pasta, nome, centro, tamanho, material, sólido, inclinação
		local p = Instance.new("Part")
		p.Name = b[3]
		p.Size = Vector3.new(b[5][1], b[5][2], b[5][3])
		p.CFrame = CFrame.new(b[4][1], b[4][2], b[4][3]) * CFrame.Angles(0, 0, math.rad(b[8] or 0))
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, b[7], b[7]
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		local m = MATS[b[6]]
		p.Color, p.Material, p.Transparency, p.Reflectance = m[1], m[2], m[3] or 0, m[4] or 0
		if b[6] == "glass" or b[6] == "light" or not b[7] then
			p.CastShadow = false
		end
		if b[3] == "CeilingLight" then
			local l = Instance.new("SurfaceLight")
			l.Face, l.Angle, l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = Enum.NormalId.Bottom, 150, 20, 0.8, rgb(255, 244, 228), false, p
		end
		p.Parent = folder(b[2], folder(b[1], root))
		if i % 400 == 0 then
			task.wait()
		end
	end
	local beds = {}
	for i, t in data.items do -- andar, pasta, peça, posição, giro, inclinação
		if t[3] == "elevator_car" then
			continue -- montada em elevator()
		end
		local m = templates[t[3]]:Clone()
		m:PivotTo(CFrame.new(t[4][1], t[4][2], t[4][3]) * CFrame.Angles(0, math.rad(t[5]), 0) * CFrame.Angles(-math.rad(t[6]), 0, 0))
		if t[7] and t[7][1] == "Lift" then -- folha do elevador: andar, x fechada, x aberta
			local cf = m:GetPivot()
			m:SetAttribute("ElevatorDoor", t[7][2])
			m:SetAttribute("ClosedCFrame", CFrame.new(-t[7][3], cf.Y, cf.Z))
			m:SetAttribute("OpenCFrame", CFrame.new(-t[7][4], cf.Y, cf.Z))
		elseif t[7] and t[7][1] == "Call" then
			local pp = prompt(m.atlas, "Elevator", "Call", Enum.KeyCode.F) -- tecla diferente da do painel
			pp:SetAttribute("ElevatorFloor", t[7][2])
		elseif t[7] and t[7][1] == "Bed" then
			local f = folder(t[2], folder(t[1], root))
			local bed = beds[t[7][2]]
			if not bed then
				bed = Instance.new("Model")
				bed.Name, bed.Parent = "HospitalBed", f
				bed:SetAttribute("Back", 30)
				bed:SetAttribute("Raised", false)
				beds[t[7][2]] = bed
			end
			m.Name, m.Parent = t[7][3], bed
			if t[7][3] == "Deck" then
				local a = Instance.new("Attachment")
				a.Name, a.Position, a.Parent = "Controls", Vector3.new(0, 1, 0), m.atlas
				local back = prompt(a, "Bed", "Move backrest", Enum.KeyCode.E, Enum.KeyCode.ButtonX)
				back.Name, back.MaxActivationDistance = "Back", 6
				local height = prompt(a, "Bed", "Raise bed", Enum.KeyCode.R, Enum.KeyCode.ButtonY)
				height.Name, height.MaxActivationDistance, height.UIOffset = "Height", 6, Vector2.new(0, -80)
				for _, y in { -1.3, 1.3 } do -- colunas que aparecem quando a cama sobe
					local c = Instance.new("Part")
					c.Name, c.Size, c.CFrame = "LiftColumn", Vector3.new(0.4, 1.2, 0.4), m:GetPivot() * CFrame.new(0, 1.1, y)
					c.Color, c.Material, c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery = rgb(190, 193, 195), Mt.Metal, true, false, false, false
					c.Parent = m
				end
			end
			continue
		elseif t[7] then -- porta: modo, grupo, aberta, dobradiça, posição fechada e aberta (x, giro) em relação à atual
			local d = t[7]
			m.WorldPivot = m:GetPivot() * CFrame.new(d[4], 0, 0)
			m:SetAttribute("DoorMode", d[1])
			m:SetAttribute("Group", d[2])
			m:SetAttribute("Open", d[3])
			m:SetAttribute("ClosedOffset", CFrame.new(d[5][1], 0, 0) * CFrame.Angles(0, math.rad(d[5][2]), 0))
			m:SetAttribute("OpenOffset", CFrame.new(d[6][1], 0, 0) * CFrame.Angles(0, math.rad(d[6][2]), 0))
			if d[1] == "Prompt" then
				prompt(m.atlas, "Door", d[3] and "Close" or "Open")
			end
		end
		m.Parent = folder(t[2], folder(t[1], root))
		if i % 100 == 0 then
			task.wait()
		end
	end

	for i, c in data.curtains do -- andar, painéis: aberta {x, y, z, largura}, fechada, giro, início, fim, some quando aberta
		local m = Instance.new("Model")
		m.Name = "Curtain"
		m:SetAttribute("Closed", false)
		for j, q in c[2] do
			local p = templates.bay_curtain_8.atlas:Clone()
			local function state(name, s)
				p:SetAttribute(name .. "CFrame", CFrame.new(s[1], s[2], s[3]) * CFrame.Angles(0, math.rad(q[3]), 0))
				p:SetAttribute(name .. "Size", Vector3.new(s[4], p.Size.Y, p.Size.Z))
			end
			state("Open", q[1])
			state("Closed", q[2])
			p:SetAttribute("From", q[4])
			p:SetAttribute("To", q[5])
			p:SetAttribute("HideOpen", q[6])
			p.Name, p.CFrame, p.Size, p.Transparency = "Panel" .. j, p:GetAttribute("OpenCFrame"), p:GetAttribute("OpenSize"), q[6] and 1 or 0
			if j == 1 then
				local a = Instance.new("Attachment")
				a.Position, a.Parent = Vector3.new(0, -2.6, 0), p
				prompt(a, "Curtain", "Close").MaxActivationDistance = 6
			end
			p.Parent = m
		end
		m.Parent = folder("Furniture", folder(c[1], root))
	end
	elevator(root, templates.elevator_car)

	for _, s in SS.Controllers:GetChildren() do
		s = s:Clone()
		s.Enabled, s.Parent = s.Name ~= "LightingSetup", root
	end

	local L = game:GetService("Lighting")
	L.ClockTime, L.GeographicLatitude, L.Brightness, L.ExposureCompensation = 10, -38, 2.4, 0
	L.Ambient, L.OutdoorAmbient = rgb(176, 173, 167), rgb(140, 144, 150)
	L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale, L.GlobalShadows = 0.1, 0.4, true
	return { problems = problems, blocks = #data.blocks, items = #data.items, instances = #root:GetDescendants() }
end
