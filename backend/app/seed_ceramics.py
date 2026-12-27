"""Common engineering ceramics and glasses.

Values are typical room-temperature figures for dense material. Ceramic strength
depends heavily on grade, surface finish and part size, so use these to compare
and shortlist, not for design.
Units: °C, MPa, GPa, g/cm³, HV, MPa·m½, W/m·K, µm/m·K.
Ceramics are rated by flexural (bending) strength because they are rarely pulled
in tension. `melting_temp` is empty where the material decomposes or softens instead.
"""


def _ceramic(name, abbreviation, category, note, *, max_t, flex, e, density, k, cte, chem, uses,
             comp=None, tensile=None, hv=None, kic=None, melt=None, tg=None, ri=None, cas=None,
             water=0, transparency="opaque", trade=None, makers=None):
    return dict(
        name=name, abbreviation=abbreviation, family="ceramic", category=category, cas_number=cas,
        description=note, glass_transition_temp=tg, melting_temp=melt, max_service_temp=max_t,
        tensile_strength=tensile, flexural_strength=flex, compressive_strength=comp, youngs_modulus=e,
        hardness_vickers=hv, fracture_toughness=kic, density=density, water_absorption=water,
        refractive_index=ri, thermal_conductivity=k, thermal_expansion=cte,
        chemical_resistance=chem, uv_resistance="excellent", transparency=transparency,
        trade_names=trade, manufacturers=makers, typical_applications=uses,
    )


CERAMICS = [
    # ── Oxides ───────────────────────────────────────────────────────────────
    _ceramic("Alumina 99.5%", "Al2O3 99.5", "oxide ceramic", "Dense sintered. The most widely used technical ceramic.",
             cas="1344-28-1", melt=2054, max_t=1700, flex=380, comp=2600, tensile=262, e=370, density=3.90,
             hv=1500, kic=4.5, k=30, cte=8.2, chem="excellent", trade="AD-995", makers="CoorsTek, Kyocera",
             uses="Electrical insulators, seals, wear parts, medical implants, lab ware"),
    _ceramic("Alumina 96%", "Al2O3 96", "oxide ceramic", "Dense sintered. Lower cost than high-purity alumina.",
             cas="1344-28-1", melt=2054, max_t=1700, flex=358, comp=2068, tensile=221, e=303, density=3.72,
             hv=1170, kic=4.5, k=25, cte=8.2, chem="good", trade="AD-96", makers="CoorsTek, Kyocera",
             uses="Circuit substrates, insulators, resistor cores, heater parts"),
    _ceramic("Yttria-Stabilized Zirconia", "3Y-TZP", "oxide ceramic",
             "3 mol% yttria, dense sintered. Very tough for a ceramic; can degrade slowly in hot, humid conditions near 200 °C.",
             cas="1314-23-4", melt=2700, max_t=1000, flex=1000, comp=2000, e=205, density=6.05,
             hv=1250, kic=8, k=2.5, cte=10.3, chem="excellent", makers="Tosoh, Kyocera, CoorsTek",
             uses="Dental crowns, knife blades, pump parts, bearings, fibre optic ferrules"),
    _ceramic("Zirconia Toughened Alumina", "ZTA", "oxide ceramic", "Alumina with added zirconia for toughness.",
             max_t=1500, flex=450, comp=2900, e=360, density=4.10, hv=1500, kic=5.5, k=27, cte=8.3,
             chem="excellent", makers="CeramTec, CoorsTek",
             uses="Hip implants, cutting inserts, wear parts, valve seats"),
    _ceramic("Magnesia", "MgO", "oxide ceramic", "Dense sintered. Slowly reacts with moisture.",
             cas="1309-48-4", melt=2852, max_t=2200, flex=200, comp=830, e=300, density=3.55,
             hv=600, kic=2, k=40, cte=13.5, chem="fair", makers="Morgan Advanced Materials",
             uses="Furnace linings, crucibles, heating element insulation"),
    _ceramic("Sapphire", "Al2O3 single crystal", "oxide ceramic",
             "Single crystal alumina. Properties depend on crystal direction.",
             cas="1317-82-4", melt=2053, max_t=1800, flex=690, comp=2940, e=470, density=3.97,
             hv=2300, kic=2, k=41, cte=7.7, ri=1.77, transparency="transparent", chem="excellent",
             makers="Kyocera, Rubicon Technology",
             uses="Watch crystals, camera covers, LED substrates, armour windows"),

    # ── Carbides ─────────────────────────────────────────────────────────────
    _ceramic("Silicon Carbide, Sintered", "SSiC", "carbide",
             "Pressureless sintered. Does not melt; decomposes near 2700 °C.",
             cas="409-21-2", max_t=1650, flex=410, comp=3900, e=410, density=3.10, hv=2600, kic=4.3,
             k=125, cte=4.0, chem="excellent", trade="Hexoloy SA", makers="Saint-Gobain, CoorsTek, Kyocera",
             uses="Mechanical seals, bearings, heat exchangers, semiconductor equipment"),
    _ceramic("Silicon Carbide, Reaction Bonded", "SiSiC", "carbide",
             "Contains some free silicon, which limits service temperature and resistance to strong alkalis.",
             cas="409-21-2", max_t=1380, flex=350, comp=2500, e=380, density=3.05, hv=2400, kic=4,
             k=140, cte=4.3, chem="good", makers="Saint-Gobain, CoorsTek",
             uses="Kiln furniture, burner nozzles, large wear parts, mirrors"),
    _ceramic("Boron Carbide", "B4C", "carbide",
             "Hot pressed. One of the hardest materials; oxidizes in air above about 600 °C.",
             cas="12069-32-8", melt=2450, max_t=600, flex=400, comp=2900, e=450, density=2.50, hv=3000,
             kic=2.9, k=30, cte=5.6, chem="excellent", makers="3M, CoorsTek",
             uses="Body armour, blasting nozzles, nuclear shielding, abrasives"),
    _ceramic("Cemented Tungsten Carbide, 6% Cobalt", "WC-6Co", "carbide",
             "Tungsten carbide grains held in cobalt metal, so tougher than a pure ceramic. Oxidizes in air above about 500 °C.",
             max_t=500, flex=2000, comp=5300, e=630, density=14.95, hv=1550, kic=10.5, k=100, cte=5.0,
             chem="good", trade="Hardmetal, Carbide", makers="Sandvik, Kennametal",
             uses="Cutting tools, drill bits, wear parts, dies, mining tools"),

    # ── Nitrides ─────────────────────────────────────────────────────────────
    _ceramic("Silicon Nitride", "Si3N4", "nitride",
             "Gas pressure sintered. Excellent thermal shock resistance. Decomposes near 1900 °C.",
             cas="12033-89-5", max_t=1200, flex=800, comp=3000, e=310, density=3.25, hv=1550, kic=7,
             k=27, cte=3.2, chem="excellent", makers="Kyocera, CeramTec, CoorsTek",
             uses="Bearing balls, turbocharger rotors, cutting tools, welding fixtures"),
    _ceramic("Aluminum Nitride", "AlN", "nitride",
             "Sintered. Conducts heat well while insulating electrically. Reacts slowly with water.",
             cas="24304-00-5", max_t=1000, flex=320, comp=2100, e=320, density=3.26, hv=1100, kic=3,
             k=170, cte=4.6, chem="fair", trade="Shapal", makers="Tokuyama, Kyocera, CeramTec",
             uses="Power electronics substrates, heat sinks, semiconductor equipment"),
    _ceramic("Hexagonal Boron Nitride", "h-BN", "nitride",
             "Hot pressed. Soft, slippery and easy to machine. Properties depend on pressing direction.",
             cas="10043-11-5", max_t=900, flex=60, comp=140, e=45, density=2.00, k=30, cte=1.0, water=None,
             chem="good", trade="Combat", makers="Saint-Gobain, 3M",
             uses="Crucibles, high-temperature insulators, release coatings, furnace parts"),

    # ── Silicates ────────────────────────────────────────────────────────────
    _ceramic("Mullite", "3Al2O3·2SiO2", "silicate ceramic", "Dense sintered. Good creep and thermal shock resistance.",
             cas="1302-93-8", melt=1840, max_t=1600, flex=180, comp=1300, e=150, density=2.80, hv=1050, kic=2.2,
             k=3.5, cte=5.3, chem="good", makers="CoorsTek, Kyocera",
             uses="Furnace tubes, kiln furniture, thermocouple sheaths"),
    _ceramic("Cordierite", "2MgO·2Al2O3·5SiO2", "silicate ceramic",
             "Dense grade. Low expansion gives excellent thermal shock resistance.",
             cas="1302-88-1", melt=1460, max_t=1300, flex=117, comp=350, e=70, density=2.60,
             k=3, cte=1.7, chem="good", makers="Corning, NGK Insulators, CoorsTek",
             uses="Catalytic converter supports, kiln shelves, burner tiles"),
    _ceramic("Steatite", "Steatite", "silicate ceramic", "Dense, made mainly from talc. Low-cost electrical insulator.",
             max_t=1000, flex=140, comp=900, e=110, density=2.70, k=2.5, cte=8.0, chem="good",
             makers="CeramTec, Morgan Advanced Materials",
             uses="Heater insulators, lamp sockets, fuse bodies, terminal blocks"),
    _ceramic("Electrical Porcelain", "Porcelain", "silicate ceramic", "Glazed, dense porcelain.",
             max_t=1000, flex=100, comp=600, e=70, density=2.40, k=2, cte=5.5, chem="excellent",
             makers="NGK Insulators, PPC Insulators",
             uses="Power line insulators, bushings, lab ware, tableware"),

    # ── Glasses ──────────────────────────────────────────────────────────────
    _ceramic("Fused Silica", "SiO2 glass", "glass",
             "Nearly pure silica glass. Practical strength depends on surface condition.",
             cas="60676-86-0", tg=1200, max_t=950, flex=52, comp=1100, tensile=48, e=73, density=2.20, hv=900,
             kic=0.75, k=1.38, cte=0.5, ri=1.458, transparency="transparent", chem="excellent",
             trade="Corning 7980, Suprasil", makers="Corning, Heraeus",
             uses="UV optics, semiconductor process tubes, lab ware, optical fibre"),
    _ceramic("Borosilicate Glass 3.3", "Borosilicate 3.3", "glass",
             "Low expansion glass. Practical strength depends on surface condition.",
             tg=525, max_t=450, flex=25, e=64, density=2.23, hv=580, kic=0.77, k=1.2, cte=3.3, ri=1.473,
             transparency="transparent", chem="excellent", trade="Duran, Pyrex, Borofloat 33", makers="Schott, Corning",
             uses="Lab glassware, cookware, sight glasses, pharmaceutical tubing"),
    _ceramic("Soda-Lime Glass", "Soda-lime", "glass",
             "Annealed float glass. The service limit is set by cracking from sudden temperature change.",
             tg=564, max_t=110, flex=45, comp=1000, e=70, density=2.50, hv=540, kic=0.75, k=1.0, cte=9.0, ri=1.52,
             transparency="transparent", chem="good", makers="Pilkington, AGC, Saint-Gobain",
             uses="Windows, bottles, jars, light bulbs, tableware"),

    # ── Glass ceramics ───────────────────────────────────────────────────────
    _ceramic("Machinable Glass Ceramic", "Macor", "glass ceramic",
             "Can be shaped with ordinary metalworking tools, with no firing afterwards.",
             max_t=800, flex=94, comp=345, e=66.9, density=2.52, hv=250, kic=1.53, k=1.46, cte=9.3, chem="fair",
             trade="Macor", makers="Corning",
             uses="Vacuum parts, prototypes, insulators, laser and aerospace fixtures"),
    _ceramic("Zero-Expansion Glass Ceramic", "Zerodur", "glass ceramic",
             "Barely changes size with temperature near room temperature.",
             max_t=600, flex=None, e=90.3, density=2.53, hv=620, kic=0.9, k=1.46, cte=0.02, ri=1.54,
             transparency="translucent", chem="excellent", trade="Zerodur", makers="Schott",
             uses="Telescope mirrors, precision optics, metrology, lithography stages"),
]
