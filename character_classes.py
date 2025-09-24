import random
import time

# Base Character class
class Character:
    def __init__(self, name, health, attack_power):
        self.name = name
        self.health = health
        self.attack_power = attack_power
        self.max_health = health  
        self.shield_active = False
        self.evade_next = False
        self.ability_cooldowns = {}

    def attack(self, opponent):
        # Randomize attack damage within a range (±20% of base attack power)
        min_damage = int(self.attack_power * 0.8)
        max_damage = int(self.attack_power * 1.2)
        damage = random.randint(min_damage, max_damage)
        
        # Check if opponent can evade
        if hasattr(opponent, 'evade_next') and opponent.evade_next:
            print(f"💨 {opponent.name} evades {self.name}'s attack!")
            opponent.evade_next = False
            return
        
        # Check if opponent has shield
        if hasattr(opponent, 'shield_active') and opponent.shield_active:
            print(f"🛡️ {opponent.name}'s shield blocks the attack!")
            opponent.shield_active = False
            return
        
        opponent.health -= damage
        print(f"⚔️ {self.name} attacks {opponent.name} for {damage} damage!")
        
        if opponent.health <= 0:
            opponent.health = 0
            print(f"💀 {opponent.name} has been defeated!")

    def heal(self):
        """Basic heal method that restores 25-35 health"""
        heal_amount = random.randint(25, 35)
        old_health = self.health
        self.health = min(self.health + heal_amount, self.max_health)
        actual_heal = self.health - old_health
        print(f"💚 {self.name} heals for {actual_heal} health! Current health: {self.health}/{self.max_health}")

    def display_stats(self):
        print(f"\n📊 {self.name}'s Stats:")
        print(f"   Health: {self.health}/{self.max_health}")
        print(f"   Attack Power: {self.attack_power}")
        if self.shield_active:
            print("   🛡️ Shield Active!")
        if self.evade_next:
            print("   💨 Evade Ready!")

    def reduce_cooldowns(self):
        """Reduce all ability cooldowns by 1"""
        for ability in self.ability_cooldowns:
            if self.ability_cooldowns[ability] > 0:
                self.ability_cooldowns[ability] -= 1

# Warrior class (inherits from Character)
class Warrior(Character):
    def __init__(self, name):
        super().__init__(name, health=140, attack_power=25)
        self.ability_cooldowns = {"stormforged_wrath": 0, "aegis_of_stone": 0}

    def stormforged_wrath(self, opponent):
        """Steel dances with wrath, and the earth trembles beneath each strike."""
        if self.ability_cooldowns["stormforged_wrath"] > 0:
            print(f"⏳ Stormforged Wrath is on cooldown for {self.ability_cooldowns['stormforged_wrath']} more turns!")
            return False
        
        print(f"⚡⚔️ {self.name} channels the fury of storms into their blade!")
        print(f"🌩️ Steel dances with wrath, and the earth trembles beneath each strike!")
        time.sleep(1)
        
        # Three attacks with increased damage
        original_attack = self.attack_power
        self.attack_power = int(self.attack_power * 1.5)
        
        for i in range(3):
            if opponent.health > 0:
                print(f"   ⚡ Tempest Strike {i+1}:")
                self.attack(opponent)
                time.sleep(0.5)
        
        self.attack_power = original_attack
        self.ability_cooldowns["stormforged_wrath"] = 4
        return True

    def aegis_of_stone(self):
        """An unyielding wall of iron and courage shields the weary heart."""
        if self.ability_cooldowns["aegis_of_stone"] > 0:
            print(f"⏳ Aegis of Stone is on cooldown for {self.ability_cooldowns['aegis_of_stone']} more turns!")
            return False
        
        print(f"🛡️⛰️ {self.name} raises the Aegis of Stone!")
        print(f"💎 An unyielding wall of iron and courage shields the weary heart!")
        self.shield_active = True
        heal_amount = random.randint(15, 25)
        old_health = self.health
        self.health = min(self.health + heal_amount, self.max_health)
        actual_heal = self.health - old_health
        print(f"💚 The stone aegis heals {self.name} for {actual_heal} health!")
        self.ability_cooldowns["aegis_of_stone"] = 3
        return True

# Mage class (inherits from Character)
class Mage(Character):
    def __init__(self, name):
        super().__init__(name, health=100, attack_power=35)
        self.ability_cooldowns = {"infernal_arcanum": 0, "runic_sanctuary": 0}

    def infernal_arcanum(self, opponent):
        """The inferno answers the mage's call, devouring shadow and stone alike."""
        if self.ability_cooldowns["infernal_arcanum"] > 0:
            print(f"⏳ Infernal Arcanum is on cooldown for {self.ability_cooldowns['infernal_arcanum']} more turns!")
            return False
        
        print(f"🔥🌋 {self.name} calls forth the Infernal Arcanum!")
        print(f"🌋 The inferno answers the mage's call, devouring shadow and stone alike!")
        
        # Check for evade/shield
        if hasattr(opponent, 'evade_next') and opponent.evade_next:
            print(f"💨 {opponent.name} evades the infernal flames!")
            opponent.evade_next = False
            self.ability_cooldowns["infernal_arcanum"] = 3
            return True
        
        if hasattr(opponent, 'shield_active') and opponent.shield_active:
            print(f"🛡️ {opponent.name}'s shield is consumed by the inferno!")
            opponent.shield_active = False
            self.ability_cooldowns["infernal_arcanum"] = 3
            return True
        
        damage = random.randint(45, 65)
        opponent.health -= damage
        print(f"🔥💥 The infernal arcanum deals {damage} damage to {opponent.name}!")
        
        if opponent.health <= 0:
            opponent.health = 0
            print(f"💀 {opponent.name} has been consumed by the inferno!")
        
        self.ability_cooldowns["infernal_arcanum"] = 3
        return True

    def runic_sanctuary(self):
        """Mystic runes swirl, bending reality to guard both flesh and spirit."""
        if self.ability_cooldowns["runic_sanctuary"] > 0:
            print(f"⏳ Runic Sanctuary is on cooldown for {self.ability_cooldowns['runic_sanctuary']} more turns!")
            return False
        
        print(f"✨📜 {self.name} conjures a Runic Sanctuary!")
        print(f"🔮 Mystic runes swirl, bending reality to guard both flesh and spirit!")
        self.shield_active = True
        
        # Mana restoration (represented as health)
        mana_restore = random.randint(20, 30)
        old_health = self.health
        self.health = min(self.health + mana_restore, self.max_health)
        actual_restore = self.health - old_health
        print(f"✨💙 The runic sanctuary restores {actual_restore} mana to {self.name}!")
        
        self.ability_cooldowns["runic_sanctuary"] = 4
        return True

# EvilWizard class (inherits from Character) - Enhanced Boss
class EvilWizard(Character):
    def __init__(self, name):
        super().__init__(name, health=200, attack_power=18)
        self.ability_cooldowns = {"searing_night_bolts": 0, "thornforged_sentinel": 0, "soul_corrupting_curse": 0}
        self.sentinel_summoning = 0  # 0 = not summoning, 1 = first move, 2 = second move (complete)
        self.sentinel_active = False
        self.cursed_target = None
        self.phase = 1  # Boss phases for difficulty scaling

    def regenerate(self):
        """Regeneration of Shadows - wounds close as darkness seeps into flesh"""
        regen_amount = 8 if self.phase == 2 else 5
        self.health += regen_amount
        self.health = min(self.health, self.max_health)
        print(f"🌑� {self.name}'s wounds seal as shadows weave through torn flesh! Regenerated {regen_amount} health!")
        print(f"🩸 Current health: {self.health}/{self.max_health}")
        
        # Phase transition at 50% health
        if self.health <= self.max_health // 2 and self.phase == 1:
            self.phase = 2
            self.attack_power += 5
            print(f"🔥💀 {self.name}'s shadow-crown blazes with malevolent power! Attack increased!")

    def wizard_attack(self, opponent):
        """Enhanced attack with chance for special abilities"""
        # Handle Thornforged Sentinel summoning (takes 2 turns)
        if self.sentinel_summoning > 0:
            self.continue_sentinel_summoning()
            return
        
        action_roll = random.randint(1, 10)
        
        if action_roll <= 3:  # 30% chance for regular attack
            self.attack(opponent)
        elif action_roll <= 6:  # 30% chance for searing night bolts
            if self.ability_cooldowns["searing_night_bolts"] == 0:
                self.searing_night_bolts(opponent)
            else:
                self.attack(opponent)
        elif action_roll <= 8:  # 20% chance for soul corrupting curse
            if self.ability_cooldowns["soul_corrupting_curse"] == 0:
                self.soul_corrupting_curse(opponent)
            else:
                self.attack(opponent)
        else:  # 20% chance for thornforged sentinel
            if self.ability_cooldowns["thornforged_sentinel"] == 0 and not self.sentinel_active:
                self.begin_sentinel_summoning()
            else:
                self.attack(opponent)

    def searing_night_bolts(self, opponent):
        """Searing Night Bolts - jagged strikes of pure shadowed fire"""
        print(f"🌑🔥 {self.name} conjures jagged bolts of shadowed fire!")
        print(f"⚡🖤 The air crackles with dark flames as searing night bolts lance forward!")
        
        if hasattr(opponent, 'evade_next') and opponent.evade_next:
            print(f"💨 {opponent.name} barely evades the searing night bolts!")
            opponent.evade_next = False
            self.ability_cooldowns["searing_night_bolts"] = 2
            return
        
        if hasattr(opponent, 'shield_active') and opponent.shield_active:
            print(f"🛡️ {opponent.name}'s shield absorbs the shadowed fire!")
            opponent.shield_active = False
            self.ability_cooldowns["searing_night_bolts"] = 2
            return
        
        damage = random.randint(28, 40)
        opponent.health -= damage
        print(f"�💀 The searing night bolts tear through flesh and spirit for {damage} damage!")
        
        self.ability_cooldowns["searing_night_bolts"] = 2

    def soul_corrupting_curse(self, opponent):
        """Soul-Corrupting Curses - hexes that wither the mind and rot the spirit"""
        print(f"🌑🔮 {self.name} weaves tendrils of soul-corrupting darkness!")
        print(f"💀✨ Whispers of despair coil around {opponent.name}...")
        self.cursed_target = opponent
        print(f"�💔 {opponent.name}'s spirit withers under the soul-corrupting curse!")
        print(f"💀 Healing magic will struggle against this spiritual rot!")
        self.ability_cooldowns["soul_corrupting_curse"] = 4

    def begin_sentinel_summoning(self):
        """Begin summoning the Thornforged Sentinel (first of two moves)"""
        print(f"🌿💀 {self.name} raises his thorn-crowned staff high!")
        print(f"⚡🌑 Dark energy pulses through the earth as roots begin to writhe...")
        print(f"🦴� Bones and shadows gather, but the ritual requires more time...")
        self.sentinel_summoning = 1

    def continue_sentinel_summoning(self):
        """Complete the Thornforged Sentinel summoning (second move)"""
        if self.sentinel_summoning == 1:
            print(f"🌿⚡ {self.name} completes the forbidden ritual!")
            print(f"🦴🌿 Roots burst from the ground, wrapping around ancient bones!")
            print(f"�🌿 The Thornforged Sentinel rises - a towering golem of roots, bone, and shadow!")
            print(f"🌹💀 Living thorns wrap around its massive frame, pulsing with dark life!")
            self.sentinel_summoning = 0
            self.sentinel_active = True
            self.ability_cooldowns["thornforged_sentinel"] = 4
        
    def sentinel_attack(self, opponent):
        """Thornforged Sentinel attacks - slow but devastating"""
        if self.sentinel_active:
            damage = random.randint(30, 40)
            
            print(f"🌿💀 The Thornforged Sentinel lumbers forward with earth-shaking steps!")
            
            if hasattr(opponent, 'evade_next') and opponent.evade_next:
                print(f"💨 {opponent.name} nimbly dodges the slow but devastating sentinel!")
                opponent.evade_next = False
                return
            
            if hasattr(opponent, 'shield_active') and opponent.shield_active:
                print(f"🛡️ {opponent.name}'s shield cracks under the sentinel's thorned fists!")
                opponent.shield_active = False
                return
            
            opponent.health -= damage
            print(f"🌹⚔️ Thorned fists crush {opponent.name} for {damage} devastating damage!")
            
            # Sentinel has chance to be destroyed after attacking
            if random.randint(1, 5) == 1:
                self.sentinel_active = False
                print(f"🌿💨 The Thornforged Sentinel crumbles back into roots and bone!")

# Archer class (inherits from Character)
class Archer(Character):
    def __init__(self, name):
        super().__init__(name, health=120, attack_power=30)
        self.ability_cooldowns = {"galewind_volley": 0, "zephyr_grace": 0}

    def galewind_volley(self, opponent):
        """Feathered flight becomes a storm of steel, striking true through shadow and fog."""
        if self.ability_cooldowns["galewind_volley"] > 0:
            print(f"⏳ Galewind Volley is on cooldown for {self.ability_cooldowns['galewind_volley']} more turns!")
            return False
        
        print(f"🏹💨 {self.name} unleashes the Galewind Volley!")
        print(f"🌪️ Feathered flight becomes a storm of steel, striking true through shadow and fog!")
        time.sleep(1)
        
        # Two arrow attacks
        for i in range(2):
            if opponent.health > 0:
                print(f"   🏹 Galewind Arrow {i+1}:")
                self.attack(opponent)
                time.sleep(0.5)
        
        self.ability_cooldowns["galewind_volley"] = 3
        return True

    def zephyr_grace(self):
        """Like leaves caught in a playful gale, the archer drifts beyond the enemy's grasp."""
        if self.ability_cooldowns["zephyr_grace"] > 0:
            print(f"⏳ Zephyr's Grace is on cooldown for {self.ability_cooldowns['zephyr_grace']} more turns!")
            return False
        
        print(f"💨🍃 {self.name} invokes Zephyr's Grace!")
        print(f"🌬️ Like leaves caught in a playful gale, the archer drifts beyond the enemy's grasp!")
        self.evade_next = True
        self.ability_cooldowns["zephyr_grace"] = 2
        return True

# Paladin class (inherits from Character)
class Paladin(Character):
    def __init__(self, name):
        super().__init__(name, health=160, attack_power=20)
        self.ability_cooldowns = {"celestial_blade": 0, "sanctuary_of_light": 0}

    def celestial_blade(self, opponent):
        """The blade glows with the wrath of the stars, purging shadow with every swing."""
        if self.ability_cooldowns["celestial_blade"] > 0:
            print(f"⏳ Celestial Blade is on cooldown for {self.ability_cooldowns['celestial_blade']} more turns!")
            return False
        
        print(f"✨⚔️ {self.name} raises the Celestial Blade!")
        print(f"🌟 The blade glows with the wrath of the stars, purging shadow with every swing!")
        
        # Check for evade/shield
        if hasattr(opponent, 'evade_next') and opponent.evade_next:
            print(f"💨 {opponent.name} evades the celestial strike!")
            opponent.evade_next = False
            self.ability_cooldowns["celestial_blade"] = 3
            return True
        
        if hasattr(opponent, 'shield_active') and opponent.shield_active:
            print(f"🛡️ {opponent.name}'s shield is pierced by starlight!")
            opponent.shield_active = False
            self.ability_cooldowns["celestial_blade"] = 3
            return True
        
        base_damage = random.randint(int(self.attack_power * 0.8), int(self.attack_power * 1.2))
        celestial_damage = random.randint(15, 25)
        total_damage = base_damage + celestial_damage
        
        opponent.health -= total_damage
        print(f"✨💥 Celestial Blade deals {base_damage} physical + {celestial_damage} starlight damage ({total_damage} total)!")
        
        if opponent.health <= 0:
            opponent.health = 0
            print(f"💀 {opponent.name} has been purified by starlight!")
        
        self.ability_cooldowns["celestial_blade"] = 3
        return True

    def sanctuary_of_light(self):
        """A sanctuary of light forms around the paladin, healing wounds and bolstering courage."""
        if self.ability_cooldowns["sanctuary_of_light"] > 0:
            print(f"⏳ Sanctuary of Light is on cooldown for {self.ability_cooldowns['sanctuary_of_light']} more turns!")
            return False
        
        print(f"✨🛡️ {self.name} conjures a Sanctuary of Light!")
        print(f"🌟 A sanctuary of light forms around the paladin, healing wounds and bolstering courage!")
        self.shield_active = True
        
        # Divine healing
        heal_amount = random.randint(30, 40)
        old_health = self.health
        self.health = min(self.health + heal_amount, self.max_health)
        actual_heal = self.health - old_health
        print(f"✨💚 The sanctuary heals {self.name} for {actual_heal} health!")
        
        self.ability_cooldowns["sanctuary_of_light"] = 5
        return True

# Fae Enchanter class (BONUS - Advanced character)
class FaeEnchanter(Character):
    def __init__(self, name):
        super().__init__(name, health=110, attack_power=28)
        self.ability_cooldowns = {"moonlit_bloom": 0, "sylvan_veil": 0}
        self.veil_active = False

    def moonlit_bloom(self, opponent):
        """Conjures luminous flora that lashes at enemies"""
        if self.ability_cooldowns["moonlit_bloom"] > 0:
            print(f"⏳ Moonlit Bloom is on cooldown for {self.ability_cooldowns['moonlit_bloom']} more turns!")
            return False
        
        print(f"✨🌸 {self.name} conjures luminous flora from the fae realm!")
        print(f"🌿💫 Glowing vines and ethereal flowers burst forth, lashing with nature's fury!")
        
        # Check for evade/shield
        if hasattr(opponent, 'evade_next') and opponent.evade_next:
            print(f"💨 {opponent.name} evades the luminous flora!")
            opponent.evade_next = False
            self.ability_cooldowns["moonlit_bloom"] = 3
            return True
        
        if hasattr(opponent, 'shield_active') and opponent.shield_active:
            print(f"🛡️ {opponent.name}'s shield is overwhelmed by the magical flora!")
            opponent.shield_active = False
            self.ability_cooldowns["moonlit_bloom"] = 3
            return True
        
        damage = random.randint(25, 35)
        opponent.health -= damage
        print(f"🌸⚡ The moonlit flora deals {damage} damage to {opponent.name}!")
        
        # Special effect: Instantly destroy Thornforged Sentinel
        if hasattr(opponent, 'sentinel_active') and opponent.sentinel_active:
            opponent.sentinel_active = False
            print(f"✨🌿 The luminous flora entangles and destroys the Thornforged Sentinel!")
            print(f"🌸 The sentinel crumbles as fae magic purifies the dark construct!")
        
        if opponent.health <= 0:
            opponent.health = 0
            print(f"💀 {opponent.name} has been overwhelmed by nature's wrath!")
        
        self.ability_cooldowns["moonlit_bloom"] = 3
        return True

    def sylvan_veil(self):
        """Wraps the battlefield in mist and fae light"""
        if self.ability_cooldowns["sylvan_veil"] > 0:
            print(f"⏳ Sylvan Veil is on cooldown for {self.ability_cooldowns['sylvan_veil']} more turns!")
            return False
        
        print(f"🌙✨ {self.name} weaves a veil of mist and fae light across the battlefield!")
        print(f"🌫️� Silvery mist swirls as otherworldly light dances through the air...")
        
        # Choose effect: either double attack power or activate protection
        import random
        effect_choice = random.randint(1, 2)
        
        if effect_choice == 1:
            # Double next attack power
            self.attack_power *= 2
            print(f"🌙✨ Moonlight dances across {self.name}'s form, infusing their strike with ethereal might!")
            print(f"🌿💫 Nature itself courses through their weapon, ready to rend shadow and stone!")
        else:
            # Activate protective veil (like evade)
            self.evade_next = True
            print(f"🌫️🛡️ A shimmering Sylvan Veil unfurls, wrapping {self.name} in mist and glimmering leaves!")
            print(f"🌟🍃 The next assault slides harmlessly past, absorbed by the fae enchantment!")
            
        
        self.veil_active = True
        self.ability_cooldowns["sylvan_veil"] = 4
        return True 


def create_character():
    print("\n" + "="*50)
    print("🏰 WELCOME TO THE CHARACTER CREATION HALL! 🏰")
    print("="*50)
    print("Choose your character class:")
    print("1. ⚔️  Warrior   - High health, stormforged wrath, aegis of stone")
    print("2. 🔥 Mage      - Powerful magic, infernal arcanum, runic sanctuary")
    print("3. 🏹 Archer    - Quick attacks, galewind volley, zephyr's grace")
    print("4. ✨ Paladin   - Balanced fighter, celestial blade, sanctuary of light")
    print("5. 🌿 Fae Enchanter - Nature magic, moonlit bloom, sylvan veil (BONUS)")
    print("="*50)

    while True:
        class_choice = input("Enter the number of your class choice (1-5): ").strip()
        if class_choice in ['1', '2', '3', '4', '5']:
            break
        print("❌ Invalid choice. Please enter a number between 1 and 5.")

    print("\n🎭 What shall we call this legendary hero?")
    name = input("Enter your character's name: ").strip()
    
    if not name:
        name = "Hero"
        print(f"🎯 No name entered. You shall be known as '{name}'!")

    print(f"\n✨ Creating {name} the mighty...")
    time.sleep(1)

    if class_choice == '1':
        character = Warrior(name)
        print(f"⚔️ {name} the Warrior has been forged in battle!")
    elif class_choice == '2':
        character = Mage(name)
        print(f"🔥 {name} the Mage crackles with arcane power!")
    elif class_choice == '3':
        character = Archer(name)
        print(f"🏹 {name} the Archer draws their bow with precision!")
    elif class_choice == '4':
        character = Paladin(name)
        print(f"✨ {name} the Paladin radiates divine light!")
    else:  # class_choice == '5'
        character = FaeEnchanter(name)
        print(f"🌿 {name} the Fae Enchanter communes with nature's spirits!")
    
    time.sleep(1)
    character.display_stats()
    return character

def show_abilities(player):
    """Display available special abilities for the character"""
    print(f"\n🌟 {player.name}'s Special Abilities:")
    
    if isinstance(player, Warrior):
        status1 = "READY" if player.ability_cooldowns["stormforged_wrath"] == 0 else f"Cooldown: {player.ability_cooldowns['stormforged_wrath']}"
        status2 = "READY" if player.ability_cooldowns["aegis_of_stone"] == 0 else f"Cooldown: {player.ability_cooldowns['aegis_of_stone']}"
        print(f"   1. ⚡ Stormforged Wrath - Triple storm strikes ({status1})")
        print(f"   2. 🛡️ Aegis of Stone - Iron wall + heal ({status2})")
    
    elif isinstance(player, Mage):
        status1 = "READY" if player.ability_cooldowns["infernal_arcanum"] == 0 else f"Cooldown: {player.ability_cooldowns['infernal_arcanum']}"
        status2 = "READY" if player.ability_cooldowns["runic_sanctuary"] == 0 else f"Cooldown: {player.ability_cooldowns['runic_sanctuary']}"
        print(f"   1. 🔥 Infernal Arcanum - Devouring inferno ({status1})")
        print(f"   2. ✨ Runic Sanctuary - Reality-bending shield ({status2})")
    
    elif isinstance(player, Archer):
        status1 = "READY" if player.ability_cooldowns["galewind_volley"] == 0 else f"Cooldown: {player.ability_cooldowns['galewind_volley']}"
        status2 = "READY" if player.ability_cooldowns["zephyr_grace"] == 0 else f"Cooldown: {player.ability_cooldowns['zephyr_grace']}"
        print(f"   1. 🏹 Galewind Volley - Storm of steel arrows ({status1})")
        print(f"   2. 💨 Zephyr's Grace - Drift beyond grasp ({status2})")
    
    elif isinstance(player, Paladin):
        status1 = "READY" if player.ability_cooldowns["celestial_blade"] == 0 else f"Cooldown: {player.ability_cooldowns['celestial_blade']}"
        status2 = "READY" if player.ability_cooldowns["sanctuary_of_light"] == 0 else f"Cooldown: {player.ability_cooldowns['sanctuary_of_light']}"
        print(f"   1. ✨ Celestial Blade - Wrath of stars ({status1})")
        print(f"   2. 🛡️ Sanctuary of Light - Divine healing ({status2})")
    
    elif isinstance(player, FaeEnchanter):
        status1 = "READY" if player.ability_cooldowns["moonlit_bloom"] == 0 else f"Cooldown: {player.ability_cooldowns['moonlit_bloom']}"
        status2 = "READY" if player.ability_cooldowns["sylvan_veil"] == 0 else f"Cooldown: {player.ability_cooldowns['sylvan_veil']}"
        print(f"   1. ✨ Moonlit Bloom - Luminous flora attack + destroy sentinel ({status1})")
        print(f"   2. 🌙 Sylvan Veil - Mist and fae light protection/power ({status2})")

def use_special_ability(player, wizard, ability_choice):
    """Handle special ability usage"""
    if isinstance(player, Warrior):
        if ability_choice == '1':
            return player.stormforged_wrath(wizard)
        elif ability_choice == '2':
            return player.aegis_of_stone()
    
    elif isinstance(player, Mage):
        if ability_choice == '1':
            return player.infernal_arcanum(wizard)
        elif ability_choice == '2':
            return player.runic_sanctuary()
    
    elif isinstance(player, Archer):
        if ability_choice == '1':
            return player.galewind_volley(wizard)
        elif ability_choice == '2':
            return player.zephyr_grace()
    
    elif isinstance(player, Paladin):
        if ability_choice == '1':
            return player.celestial_blade(wizard)
        elif ability_choice == '2':
            return player.sanctuary_of_light()
    
    elif isinstance(player, FaeEnchanter):
        if ability_choice == '1':
            return player.moonlit_bloom(wizard)
        elif ability_choice == '2':
            return player.sylvan_veil()
    
    print("❌ Invalid ability choice!")
    return False

def battle(player, wizard):
    """Enhanced turn-based battle system"""
    print(f"\n" + "="*60)
    print(f"⚔️  EPIC BATTLE BEGINS! ⚔️")
    print(f"🦸 {player.name} vs 🧙‍♂️ {wizard.name}")
    print("="*60)
    
    turn_count = 0
    
    while wizard.health > 0 and player.health > 0:
        turn_count += 1
        print(f"\n🗡️ ═══ TURN {turn_count} ═══")
        print(f"🦸 {player.name}: {player.health}/{player.max_health} HP")
        print(f"🧙‍♂️ {wizard.name}: {wizard.health}/{wizard.max_health} HP")
        if wizard.sentinel_summoning > 0:
            print(f"🌿⚡ Thornforged Sentinel: Summoning... ({wizard.sentinel_summoning}/2)")
        elif wizard.sentinel_active:
            print(f"🌿💀 Thornforged Sentinel: ACTIVE")
        
        print(f"\n--- {player.name}'s Turn ---")
        print("1. ⚔️  Attack")
        print("2. 🌟 Special Ability")
        print("3. 💚 Heal")
        print("4. 📊 View Stats")

        while True:
            choice = input("Choose your action (1-4): ").strip()
            if choice in ['1', '2', '3', '4']:
                break
            print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")

        action_taken = True
        
        if choice == '1':
            # Handle Fae Enchanter's sylvan veil power boost
            if isinstance(player, FaeEnchanter) and player.attack_power > 28:
                print(f"✨🌿 {player.name}'s fae magic surges through their attack!")
                time.sleep(1)
            
            player.attack(wizard)
            
            # Reset fae enchanter attack power after boosted attack
            if isinstance(player, FaeEnchanter) and player.attack_power > 28:
                player.attack_power = 28
                print(f"🌙 The fae magic fades back to the ethereal realm...")
        
        elif choice == '2':
            show_abilities(player)
            while True:
                ability_choice = input("Choose ability (1-2): ").strip()
                if ability_choice in ['1', '2']:
                    break
                print("❌ Invalid choice. Please enter 1 or 2.")
            
            action_taken = use_special_ability(player, wizard, ability_choice)
            if not action_taken:
                print("🔄 Choose a different action...")
                continue
        
        elif choice == '3':
            # Handle curse effect on healing
            if hasattr(wizard, 'cursed_target') and wizard.cursed_target == player:
                print(f"💀 The curse weakens your healing magic!")
                heal_amount = random.randint(15, 25)  # Reduced healing
                old_health = player.health
                player.health = min(player.health + heal_amount, player.max_health)
                actual_heal = player.health - old_health
                print(f"💚 {player.name} heals for only {actual_heal} health due to the curse!")
            else:
                player.heal()
        
        elif choice == '4':
            player.display_stats()
            wizard.display_stats() if hasattr(wizard, 'display_stats') else print(f"🧙‍♂️ {wizard.name}: {wizard.health}/{wizard.max_health} HP")
            action_taken = False

        if not action_taken:
            continue

        # Check if wizard is defeated
        if wizard.health <= 0:
            break

        # Wizard's turn
        print(f"\n--- {wizard.name}'s Turn ---")
        time.sleep(1)
        
        # Wizard regenerates
        wizard.regenerate()
        
        # Wizard attacks (using enhanced AI)
        if hasattr(wizard, 'wizard_attack'):
            wizard.wizard_attack(player)
        else:
            wizard.attack(player)
        
        # Thornforged Sentinel attacks
        if hasattr(wizard, 'sentinel_attack'):
            wizard.sentinel_attack(player)
        
        # Reduce cooldowns for both characters
        player.reduce_cooldowns()
        wizard.reduce_cooldowns()
        
        time.sleep(2)  # Pause for dramatic effect

    # Battle end messages
    print("\n" + "="*60)
    if player.health <= 0:
        print(f"💀 DEFEAT! {player.name} has fallen in battle...")
        print(f"🧙‍♂️ {wizard.name} cackles with evil triumph!")
        print("The realm falls into darkness... 🌑")
    else:
        print(f"🏆 VICTORY! {wizard.name} has been vanquished!")
        print(f"🦸 {player.name} stands triumphant!")
        print("The realm is saved! Light returns to the land! ✨")
        print(f"\n🎉 Battle completed in {turn_count} turns!")
    print("="*60)

def main():
    """Main game function with enhanced intro and gameplay"""
    print("🕯️ ENTER THE DOMINION OF KAELTHORN 🕯️")
    print("🌑 THE SHADOW COURT AWAITS 🌑")
    print("""
 ❄️ As a dark coldness encapsulates the land, whispers spread of the return of Kaelthorn, the thorn-crowned sorcerer. ❄️
   
Kaelthorn's shadow coils across kingdoms, 
his curses gnaw at the marrow of the brave, 
and his voice turns loyalty into ash.
Those who stand against him face not just his power, 
but the weight of despair itself.

💀 King Kaelthorn possesses:
    • Regeneration of Shadows – wounds close as darkness seeps into flesh.
    • Searing Night Bolts – jagged strikes of pure shadowed fire.
    • Thornforged Sentinel – a towering golem of roots, bone, and shadow, wrapped in living thorns, slow but devastating.
    • Soul-Corrupting Curses – hexes that wither the mind and rot the spirit.
   
🦸 ⚔️ Steel your will — for against Kaelthorn, even the brave may break.
""")
    
    input("⚔️ Press ENTER to begin your quest... ")
    
    # Character creation
    player = create_character()
    
    # Pre-battle preparation
    print(f"\n🌙 As {player.name} approaches the obsidian spire of Kaelthorn's dominion...")
    time.sleep(2)
    print("🌩️ Thunder rumbles, as thorned shadows writhe across the storm-charged sky!")
    time.sleep(1)
    print("🚪 The massive thorn-wreathed doors groan open, as if alive...")
    time.sleep(2)
    
    # Create the enhanced evil wizard
    wizard = EvilWizard("King Kaelthorn")
    print(f"\n🧙‍♂️ A voice of velvet and venom echoes: '{wizard.name} speaks from the shadows...'")
    time.sleep(1)
    print(f"'{player.name}, do you think courage alone can withstand me?'")
    time.sleep(2)
    print(f"🌿 From the darkness behind him, the Thornforged Sentinel stirs, its roots and thorns writhing in anticipation...")
    time.sleep(2)
    
    # Start the epic battle
    print("\n⚔️ The clash begins! Steel yourself, hero...")
    battle(player, wizard)
    
    # Post-battle
    print(f"\n📖 The tale of {player.name} will echo through the ages, whispered in shadow and flame...")
    print("✨ Thank you for playing! ✨")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚔️ Battle interrupted! King Kaelthorn escapes... for now.")
        print("💫 Thanks for playing! Come back to finish your quest!")
    except Exception as e:
        print(f"\n💥 An unexpected error occurred: {e}")
        print("🔮 The magical energies are unstable... please try again!")
        