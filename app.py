from flask import Flask, render_template, request, jsonify, session, redirect
import random
import json
from character_classes import Character, Warrior, Mage, Archer, Paladin, FaeEnchanter, EvilWizard

app = Flask(__name__)
app.secret_key = 'rpg_battle_secret_key_12345'  # Change this in production

@app.route('/')
def index():
    """Main page with character selection"""
    return render_template('index.html')

@app.route('/create_character', methods=['POST'])
def create_character():
    """Create a character based on user selection"""
    data = request.json
    class_choice = data.get('class')
    name = data.get('name', 'Hero').strip() or 'Hero'
    
    # Create character based on class
    if class_choice == '1':
        character = Warrior(name)
    elif class_choice == '2':
        character = Mage(name)
    elif class_choice == '3':
        character = Archer(name)
    elif class_choice == '4':
        character = Paladin(name)
    elif class_choice == '5':
        character = FaeEnchanter(name)
    else:
        return jsonify({'error': 'Invalid character class'}), 400
    
    # Store character in session
    session['player'] = serialize_character(character)
    
    # Create the evil wizard boss
    wizard = EvilWizard("King Kaelthorn")
    session['wizard'] = serialize_character(wizard)
    session['turn_count'] = 0
    
    return jsonify({
        'success': True,
        'player': serialize_character(character),
        'wizard': serialize_character(wizard)
    })

@app.route('/game')
def game():
    """Game battle page"""
    if 'player' not in session:
        return redirect('/')
    return render_template('game.html')

@app.route('/get_game_state')
def get_game_state():
    """Get current game state"""
    if 'player' not in session:
        return jsonify({'error': 'No active game'}), 400
    
    return jsonify({
        'player': session['player'],
        'wizard': session['wizard'],
        'turn_count': session.get('turn_count', 0)
    })

@app.route('/player_action', methods=['POST'])
def player_action():
    """Handle player action during battle"""
    if 'player' not in session:
        return jsonify({'error': 'No active game'}), 400
    
    data = request.json
    action = data.get('action')
    
    # Deserialize characters
    player = deserialize_character(session['player'])
    wizard = deserialize_character(session['wizard'])
    
    messages = []
    action_successful = True
    
    # Handle player action
    if action == 'attack':
        # Handle Fae Enchanter's sylvan veil power boost
        if isinstance(player, FaeEnchanter) and player.attack_power > 28:
            messages.append(f"✨🌿 {player.name}'s fae magic surges through their attack!")
        
        attack_messages = perform_attack(player, wizard)
        messages.extend(attack_messages)
        
        # Reset fae enchanter attack power after boosted attack
        if isinstance(player, FaeEnchanter) and player.attack_power > 28:
            player.attack_power = 28
            messages.append("🌙 The fae magic fades back to the ethereal realm...")
    
    elif action == 'heal':
        # Handle curse effect on healing
        if hasattr(wizard, 'cursed_target') and wizard.cursed_target == player:
            messages.append("💀 The curse weakens your healing magic!")
            heal_amount = random.randint(15, 25)  # Reduced healing
            old_health = player.health
            player.health = min(player.health + heal_amount, player.max_health)
            actual_heal = player.health - old_health
            messages.append(f"💚 {player.name} heals for only {actual_heal} health due to the curse!")
        else:
            heal_messages = perform_heal(player)
            messages.extend(heal_messages)
    
    elif action.startswith('ability_'):
        ability_num = action.split('_')[1]
        success, ability_messages = use_special_ability(player, wizard, ability_num)
        messages.extend(ability_messages)
        action_successful = success
    
    # Check if wizard is defeated
    battle_over = False
    victory = False
    
    if wizard.health <= 0:
        battle_over = True
        victory = True
        messages.append("🏆 VICTORY! King Kaelthorn has been vanquished!")
        messages.append(f"🦸 {player.name} stands triumphant!")
        messages.append("The realm is saved! Light returns to the land! ✨")
    elif not action_successful:
        # If action wasn't successful, don't process wizard turn
        pass
    else:
        # Wizard's turn
        session['turn_count'] = session.get('turn_count', 0) + 1
        wizard_messages = wizard_turn(wizard, player)
        messages.extend(wizard_messages)
        
        # Check if player is defeated
        if player.health <= 0:
            battle_over = True
            victory = False
            messages.append("💀 DEFEAT! You have fallen in battle...")
            messages.append("🧙‍♂️ King Kaelthorn cackles with evil triumph!")
            messages.append("The realm falls into darkness... 🌑")
        else:
            # Reduce cooldowns
            player.reduce_cooldowns()
            wizard.reduce_cooldowns()
    
    # Update session
    session['player'] = serialize_character(player)
    session['wizard'] = serialize_character(wizard)
    
    return jsonify({
        'success': action_successful,
        'messages': messages,
        'player': serialize_character(player),
        'wizard': serialize_character(wizard),
        'battle_over': battle_over,
        'victory': victory,
        'turn_count': session.get('turn_count', 0)
    })

@app.route('/get_abilities')
def get_abilities():
    """Get available abilities for the current player"""
    if 'player' not in session:
        return jsonify({'error': 'No active game'}), 400
    
    player = deserialize_character(session['player'])
    abilities = []
    
    if isinstance(player, Warrior):
        abilities = [
            {
                'id': '1',
                'name': 'Stormforged Wrath',
                'description': 'Triple storm strikes',
                'cooldown': player.ability_cooldowns.get("stormforged_wrath", 0),
                'icon': '⚡'
            },
            {
                'id': '2', 
                'name': 'Aegis of Stone',
                'description': 'Iron wall + heal',
                'cooldown': player.ability_cooldowns.get("aegis_of_stone", 0),
                'icon': '🛡️'
            }
        ]
    elif isinstance(player, Mage):
        abilities = [
            {
                'id': '1',
                'name': 'Infernal Arcanum', 
                'description': 'Devouring inferno',
                'cooldown': player.ability_cooldowns.get("infernal_arcanum", 0),
                'icon': '🔥'
            },
            {
                'id': '2',
                'name': 'Runic Sanctuary',
                'description': 'Reality-bending shield',
                'cooldown': player.ability_cooldowns.get("runic_sanctuary", 0),
                'icon': '✨'
            }
        ]
    elif isinstance(player, Archer):
        abilities = [
            {
                'id': '1',
                'name': 'Galewind Volley',
                'description': 'Storm of steel arrows',
                'cooldown': player.ability_cooldowns.get("galewind_volley", 0),
                'icon': '🏹'
            },
            {
                'id': '2',
                'name': "Zephyr's Grace",
                'description': 'Drift beyond grasp',
                'cooldown': player.ability_cooldowns.get("zephyr_grace", 0),
                'icon': '💨'
            }
        ]
    elif isinstance(player, Paladin):
        abilities = [
            {
                'id': '1',
                'name': 'Celestial Blade',
                'description': 'Wrath of stars',
                'cooldown': player.ability_cooldowns.get("celestial_blade", 0),
                'icon': '✨'
            },
            {
                'id': '2',
                'name': 'Sanctuary of Light',
                'description': 'Divine healing',
                'cooldown': player.ability_cooldowns.get("sanctuary_of_light", 0),
                'icon': '🛡️'
            }
        ]
    elif isinstance(player, FaeEnchanter):
        abilities = [
            {
                'id': '1',
                'name': 'Moonlit Bloom',
                'description': 'Luminous flora attack + destroy sentinel',
                'cooldown': player.ability_cooldowns.get("moonlit_bloom", 0),
                'icon': '✨'
            },
            {
                'id': '2',
                'name': 'Sylvan Veil',
                'description': 'Mist and fae light protection/power',
                'cooldown': player.ability_cooldowns.get("sylvan_veil", 0),
                'icon': '🌙'
            }
        ]
    
    return jsonify({'abilities': abilities})

def serialize_character(character):
    """Convert character object to dictionary for JSON storage"""
    data = {
        'name': character.name,
        'health': character.health,
        'max_health': character.max_health,
        'attack_power': character.attack_power,
        'shield_active': character.shield_active,
        'evade_next': character.evade_next,
        'ability_cooldowns': character.ability_cooldowns,
        'class_type': character.__class__.__name__
    }
    
    # Add boss-specific attributes
    if isinstance(character, EvilWizard):
        data.update({
            'sentinel_summoning': character.sentinel_summoning,
            'sentinel_active': character.sentinel_active,
            'cursed_target': character.cursed_target.name if character.cursed_target else None,
            'phase': character.phase
        })
    
    # Add fae enchanter specific attributes
    if isinstance(character, FaeEnchanter):
        data['veil_active'] = character.veil_active
    
    return data

def deserialize_character(data):
    """Convert dictionary back to character object"""
    class_type = data['class_type']
    name = data['name']
    
    # Create appropriate character type
    if class_type == 'Warrior':
        character = Warrior(name)
    elif class_type == 'Mage':
        character = Mage(name)
    elif class_type == 'Archer':
        character = Archer(name)
    elif class_type == 'Paladin':
        character = Paladin(name)
    elif class_type == 'FaeEnchanter':
        character = FaeEnchanter(name)
    elif class_type == 'EvilWizard':
        character = EvilWizard(name)
    else:
        character = Character(name, data['health'], data['attack_power'])
    
    # Restore state
    character.health = data['health']
    character.max_health = data['max_health']
    character.attack_power = data['attack_power']
    character.shield_active = data['shield_active']
    character.evade_next = data['evade_next']
    character.ability_cooldowns = data['ability_cooldowns']
    
    # Restore boss-specific attributes
    if isinstance(character, EvilWizard):
        character.sentinel_summoning = data.get('sentinel_summoning', 0)
        character.sentinel_active = data.get('sentinel_active', False)
        character.cursed_target = None  # Will be set during battle if needed
        character.phase = data.get('phase', 1)
    
    # Restore fae enchanter specific attributes
    if isinstance(character, FaeEnchanter):
        character.veil_active = data.get('veil_active', False)
    
    return character

def perform_attack(attacker, opponent):
    """Perform attack and return messages"""
    messages = []
    
    # Randomize attack damage within a range (±20% of base attack power)
    min_damage = int(attacker.attack_power * 0.8)
    max_damage = int(attacker.attack_power * 1.2)
    damage = random.randint(min_damage, max_damage)
    
    # Check if opponent can evade
    if hasattr(opponent, 'evade_next') and opponent.evade_next:
        messages.append(f"💨 {opponent.name} evades {attacker.name}'s attack!")
        opponent.evade_next = False
        return messages
    
    # Check if opponent has shield
    if hasattr(opponent, 'shield_active') and opponent.shield_active:
        messages.append(f"🛡️ {opponent.name}'s shield blocks the attack!")
        opponent.shield_active = False
        return messages
    
    opponent.health -= damage
    messages.append(f"⚔️ {attacker.name} attacks {opponent.name} for {damage} damage!")
    
    if opponent.health <= 0:
        opponent.health = 0
        messages.append(f"💀 {opponent.name} has been defeated!")
    
    return messages

def perform_heal(character):
    """Perform heal and return messages"""
    messages = []
    heal_amount = random.randint(25, 35)
    old_health = character.health
    character.health = min(character.health + heal_amount, character.max_health)
    actual_heal = character.health - old_health
    messages.append(f"💚 {character.name} heals for {actual_heal} health! Current health: {character.health}/{character.max_health}")
    return messages

def use_special_ability(player, wizard, ability_choice):
    """Use special ability and return success status and messages"""
    messages = []
    
    if isinstance(player, Warrior):
        if ability_choice == '1':
            if player.ability_cooldowns.get("stormforged_wrath", 0) > 0:
                return False, [f"⏳ Stormforged Wrath is on cooldown for {player.ability_cooldowns['stormforged_wrath']} more turns!"]
            
            messages.append(f"⚡⚔️ {player.name} channels the fury of storms into their blade!")
            messages.append("🌩️ Steel dances with wrath, and the earth trembles beneath each strike!")
            
            # Three attacks with increased damage
            original_attack = player.attack_power
            player.attack_power = int(player.attack_power * 1.5)
            
            for i in range(3):
                if wizard.health > 0:
                    messages.append(f"   ⚡ Tempest Strike {i+1}:")
                    attack_messages = perform_attack(player, wizard)
                    messages.extend(attack_messages)
            
            player.attack_power = original_attack
            player.ability_cooldowns["stormforged_wrath"] = 4
            return True, messages
            
        elif ability_choice == '2':
            if player.ability_cooldowns.get("aegis_of_stone", 0) > 0:
                return False, [f"⏳ Aegis of Stone is on cooldown for {player.ability_cooldowns['aegis_of_stone']} more turns!"]
            
            messages.append(f"🛡️⛰️ {player.name} raises the Aegis of Stone!")
            messages.append("💎 An unyielding wall of iron and courage shields the weary heart!")
            player.shield_active = True
            heal_amount = random.randint(15, 25)
            old_health = player.health
            player.health = min(player.health + heal_amount, player.max_health)
            actual_heal = player.health - old_health
            messages.append(f"💚 The stone aegis heals {player.name} for {actual_heal} health!")
            player.ability_cooldowns["aegis_of_stone"] = 3
            return True, messages
    
    elif isinstance(player, Mage):
        if ability_choice == '1':
            if player.ability_cooldowns.get("infernal_arcanum", 0) > 0:
                return False, [f"⏳ Infernal Arcanum is on cooldown for {player.ability_cooldowns['infernal_arcanum']} more turns!"]
            
            messages.append(f"🔥🌋 {player.name} calls forth the Infernal Arcanum!")
            messages.append("🌋 The inferno answers the mage's call, devouring shadow and stone alike!")
            
            # Check for evade/shield
            if hasattr(wizard, 'evade_next') and wizard.evade_next:
                messages.append(f"💨 {wizard.name} evades the infernal flames!")
                wizard.evade_next = False
                player.ability_cooldowns["infernal_arcanum"] = 3
                return True, messages
            
            if hasattr(wizard, 'shield_active') and wizard.shield_active:
                messages.append(f"🛡️ {wizard.name}'s shield is consumed by the inferno!")
                wizard.shield_active = False
                player.ability_cooldowns["infernal_arcanum"] = 3
                return True, messages
            
            damage = random.randint(45, 65)
            wizard.health -= damage
            messages.append(f"🔥💥 The infernal arcanum deals {damage} damage to {wizard.name}!")
            
            if wizard.health <= 0:
                wizard.health = 0
                messages.append(f"💀 {wizard.name} has been consumed by the inferno!")
            
            player.ability_cooldowns["infernal_arcanum"] = 3
            return True, messages
            
        elif ability_choice == '2':
            if player.ability_cooldowns.get("runic_sanctuary", 0) > 0:
                return False, [f"⏳ Runic Sanctuary is on cooldown for {player.ability_cooldowns['runic_sanctuary']} more turns!"]
            
            messages.append(f"✨📜 {player.name} conjures a Runic Sanctuary!")
            messages.append("🔮 Mystic runes swirl, bending reality to guard both flesh and spirit!")
            player.shield_active = True
            
            # Mana restoration (represented as health)
            mana_restore = random.randint(20, 30)
            old_health = player.health
            player.health = min(player.health + mana_restore, player.max_health)
            actual_restore = player.health - old_health
            messages.append(f"✨💙 The runic sanctuary restores {actual_restore} mana to {player.name}!")
            
            player.ability_cooldowns["runic_sanctuary"] = 4
            return True, messages
    
    elif isinstance(player, Archer):
        if ability_choice == '1':
            if player.ability_cooldowns.get("galewind_volley", 0) > 0:
                return False, [f"⏳ Galewind Volley is on cooldown for {player.ability_cooldowns['galewind_volley']} more turns!"]
            
            messages.append(f"🏹💨 {player.name} unleashes the Galewind Volley!")
            messages.append("🌪️ Feathered flight becomes a storm of steel, striking true through shadow and fog!")
            
            # Two arrow attacks
            for i in range(2):
                if wizard.health > 0:
                    messages.append(f"   🏹 Galewind Arrow {i+1}:")
                    attack_messages = perform_attack(player, wizard)
                    messages.extend(attack_messages)
            
            player.ability_cooldowns["galewind_volley"] = 3
            return True, messages
            
        elif ability_choice == '2':
            if player.ability_cooldowns.get("zephyr_grace", 0) > 0:
                return False, [f"⏳ Zephyr's Grace is on cooldown for {player.ability_cooldowns['zephyr_grace']} more turns!"]
            
            messages.append(f"💨🍃 {player.name} invokes Zephyr's Grace!")
            messages.append("🌬️ Like leaves caught in a playful gale, the archer drifts beyond the enemy's grasp!")
            player.evade_next = True
            player.ability_cooldowns["zephyr_grace"] = 2
            return True, messages
    
    elif isinstance(player, Paladin):
        if ability_choice == '1':
            if player.ability_cooldowns.get("celestial_blade", 0) > 0:
                return False, [f"⏳ Celestial Blade is on cooldown for {player.ability_cooldowns['celestial_blade']} more turns!"]
            
            messages.append(f"✨⚔️ {player.name} raises the Celestial Blade!")
            messages.append("🌟 The blade glows with the wrath of the stars, purging shadow with every swing!")
            
            # Check for evade/shield
            if hasattr(wizard, 'evade_next') and wizard.evade_next:
                messages.append(f"💨 {wizard.name} evades the celestial strike!")
                wizard.evade_next = False
                player.ability_cooldowns["celestial_blade"] = 3
                return True, messages
            
            if hasattr(wizard, 'shield_active') and wizard.shield_active:
                messages.append(f"🛡️ {wizard.name}'s shield is pierced by starlight!")
                wizard.shield_active = False
                player.ability_cooldowns["celestial_blade"] = 3
                return True, messages
            
            base_damage = random.randint(int(player.attack_power * 0.8), int(player.attack_power * 1.2))
            celestial_damage = random.randint(15, 25)
            total_damage = base_damage + celestial_damage
            
            wizard.health -= total_damage
            messages.append(f"✨💥 Celestial Blade deals {base_damage} physical + {celestial_damage} starlight damage ({total_damage} total)!")
            
            if wizard.health <= 0:
                wizard.health = 0
                messages.append(f"💀 {wizard.name} has been purified by starlight!")
            
            player.ability_cooldowns["celestial_blade"] = 3
            return True, messages
            
        elif ability_choice == '2':
            if player.ability_cooldowns.get("sanctuary_of_light", 0) > 0:
                return False, [f"⏳ Sanctuary of Light is on cooldown for {player.ability_cooldowns['sanctuary_of_light']} more turns!"]
            
            messages.append(f"✨🛡️ {player.name} conjures a Sanctuary of Light!")
            messages.append("🌟 A sanctuary of light forms around the paladin, healing wounds and bolstering courage!")
            player.shield_active = True
            
            # Divine healing
            heal_amount = random.randint(30, 40)
            old_health = player.health
            player.health = min(player.health + heal_amount, player.max_health)
            actual_heal = player.health - old_health
            messages.append(f"✨💚 The sanctuary heals {player.name} for {actual_heal} health!")
            
            player.ability_cooldowns["sanctuary_of_light"] = 5
            return True, messages
    
    elif isinstance(player, FaeEnchanter):
        if ability_choice == '1':
            if player.ability_cooldowns.get("moonlit_bloom", 0) > 0:
                return False, [f"⏳ Moonlit Bloom is on cooldown for {player.ability_cooldowns['moonlit_bloom']} more turns!"]
            
            messages.append(f"✨🌸 {player.name} conjures luminous flora from the fae realm!")
            messages.append("🌿💫 Glowing vines and ethereal flowers burst forth, lashing with nature's fury!")
            
            # Check for evade/shield
            if hasattr(wizard, 'evade_next') and wizard.evade_next:
                messages.append(f"💨 {wizard.name} evades the luminous flora!")
                wizard.evade_next = False
                player.ability_cooldowns["moonlit_bloom"] = 3
                return True, messages
            
            if hasattr(wizard, 'shield_active') and wizard.shield_active:
                messages.append(f"🛡️ {wizard.name}'s shield is overwhelmed by the magical flora!")
                wizard.shield_active = False
                player.ability_cooldowns["moonlit_bloom"] = 3
                return True, messages
            
            damage = random.randint(25, 35)
            wizard.health -= damage
            messages.append(f"🌸⚡ The moonlit flora deals {damage} damage to {wizard.name}!")
            
            # Special effect: Instantly destroy Thornforged Sentinel
            if hasattr(wizard, 'sentinel_active') and wizard.sentinel_active:
                wizard.sentinel_active = False
                messages.append("✨🌿 The luminous flora entangles and destroys the Thornforged Sentinel!")
                messages.append("🌸 The sentinel crumbles as fae magic purifies the dark construct!")
            
            if wizard.health <= 0:
                wizard.health = 0
                messages.append(f"💀 {wizard.name} has been overwhelmed by nature's wrath!")
            
            player.ability_cooldowns["moonlit_bloom"] = 3
            return True, messages
            
        elif ability_choice == '2':
            if player.ability_cooldowns.get("sylvan_veil", 0) > 0:
                return False, [f"⏳ Sylvan Veil is on cooldown for {player.ability_cooldowns['sylvan_veil']} more turns!"]
            
            messages.append(f"🌙✨ {player.name} weaves a veil of mist and fae light across the battlefield!")
            messages.append("🌫️💫 Silvery mist swirls as otherworldly light dances through the air...")
            
            # Choose effect: either double attack power or activate protection
            effect_choice = random.randint(1, 2)
            
            if effect_choice == 1:
                # Double next attack power
                player.attack_power *= 2
                messages.append(f"🌙✨ Moonlight dances across {player.name}'s form, infusing their strike with ethereal might!")
                messages.append("🌿💫 Nature itself courses through their weapon, ready to rend shadow and stone!")
            else:
                # Activate protective veil (like evade)
                player.evade_next = True
                messages.append(f"🌫️🛡️ A shimmering Sylvan Veil unfurls, wrapping {player.name} in mist and glimmering leaves!")
                messages.append("🌟🍃 The next assault slides harmlessly past, absorbed by the fae enchantment!")
                
            player.veil_active = True
            player.ability_cooldowns["sylvan_veil"] = 4
            return True, messages
    
    return False, ["❌ Invalid ability choice!"]

def wizard_turn(wizard, player):
    """Process wizard turn and return messages"""
    messages = []
    
    # Wizard regenerates
    if wizard.phase == 2:
        regen_amount = 8
    else:
        regen_amount = 5
    
    wizard.health += regen_amount
    wizard.health = min(wizard.health, wizard.max_health)
    messages.append(f"🌑💫 {wizard.name}'s wounds seal as shadows weave through torn flesh! Regenerated {regen_amount} health!")
    
    # Phase transition at 50% health
    if wizard.health <= wizard.max_health // 2 and wizard.phase == 1:
        wizard.phase = 2
        wizard.attack_power += 5
        messages.append(f"🔥💀 {wizard.name}'s shadow-crown blazes with malevolent power! Attack increased!")
    
    # Handle Thornforged Sentinel summoning (takes 2 turns)
    if wizard.sentinel_summoning > 0:
        if wizard.sentinel_summoning == 1:
            messages.append(f"🌿⚡ {wizard.name} completes the forbidden ritual!")
            messages.append("🦴🌿 Roots burst from the ground, wrapping around ancient bones!")
            messages.append("💀🌿 The Thornforged Sentinel rises - a towering golem of roots, bone, and shadow!")
            messages.append("🌹💀 Living thorns wrap around its massive frame, pulsing with dark life!")
            wizard.sentinel_summoning = 0
            wizard.sentinel_active = True
            wizard.ability_cooldowns["thornforged_sentinel"] = 4
        return messages
    
    # Wizard AI behavior
    action_roll = random.randint(1, 10)
    
    if action_roll <= 3:  # 30% chance for regular attack
        attack_messages = perform_attack(wizard, player)
        messages.extend(attack_messages)
    elif action_roll <= 6:  # 30% chance for searing night bolts
        if wizard.ability_cooldowns.get("searing_night_bolts", 0) == 0:
            messages.extend(wizard_searing_night_bolts(wizard, player))
        else:
            attack_messages = perform_attack(wizard, player)
            messages.extend(attack_messages)
    elif action_roll <= 8:  # 20% chance for soul corrupting curse
        if wizard.ability_cooldowns.get("soul_corrupting_curse", 0) == 0:
            messages.extend(wizard_soul_corrupting_curse(wizard, player))
        else:
            attack_messages = perform_attack(wizard, player)
            messages.extend(attack_messages)
    else:  # 20% chance for thornforged sentinel
        if wizard.ability_cooldowns.get("thornforged_sentinel", 0) == 0 and not wizard.sentinel_active:
            messages.extend(wizard_begin_sentinel_summoning(wizard))
        else:
            attack_messages = perform_attack(wizard, player)
            messages.extend(attack_messages)
    
    # Thornforged Sentinel attacks
    if wizard.sentinel_active:
        sentinel_messages = wizard_sentinel_attack(wizard, player)
        messages.extend(sentinel_messages)
    
    return messages

def wizard_searing_night_bolts(wizard, player):
    """Wizard's searing night bolts ability"""
    messages = []
    messages.append(f"🌑🔥 {wizard.name} conjures jagged bolts of shadowed fire!")
    messages.append("⚡🖤 The air crackles with dark flames as searing night bolts lance forward!")
    
    if hasattr(player, 'evade_next') and player.evade_next:
        messages.append(f"💨 {player.name} barely evades the searing night bolts!")
        player.evade_next = False
        wizard.ability_cooldowns["searing_night_bolts"] = 2
        return messages
    
    if hasattr(player, 'shield_active') and player.shield_active:
        messages.append(f"🛡️ {player.name}'s shield absorbs the shadowed fire!")
        player.shield_active = False
        wizard.ability_cooldowns["searing_night_bolts"] = 2
        return messages
    
    damage = random.randint(28, 40)
    player.health -= damage
    messages.append(f"🔥💀 The searing night bolts tear through flesh and spirit for {damage} damage!")
    
    wizard.ability_cooldowns["searing_night_bolts"] = 2
    return messages

def wizard_soul_corrupting_curse(wizard, player):
    """Wizard's soul corrupting curse ability"""
    messages = []
    messages.append(f"🌑🔮 {wizard.name} weaves tendrils of soul-corrupting darkness!")
    messages.append(f"💀✨ Whispers of despair coil around {player.name}...")
    wizard.cursed_target = player
    messages.append(f"🔮💔 {player.name}'s spirit withers under the soul-corrupting curse!")
    messages.append("💀 Healing magic will struggle against this spiritual rot!")
    wizard.ability_cooldowns["soul_corrupting_curse"] = 4
    return messages

def wizard_begin_sentinel_summoning(wizard):
    """Begin summoning the Thornforged Sentinel"""
    messages = []
    messages.append(f"🌿💀 {wizard.name} raises his thorn-crowned staff high!")
    messages.append("⚡🌑 Dark energy pulses through the earth as roots begin to writhe...")
    messages.append("🦴💫 Bones and shadows gather, but the ritual requires more time...")
    wizard.sentinel_summoning = 1
    return messages

def wizard_sentinel_attack(wizard, player):
    """Thornforged Sentinel attacks"""
    messages = []
    damage = random.randint(30, 40)
    
    messages.append("🌿💀 The Thornforged Sentinel lumbers forward with earth-shaking steps!")
    
    if hasattr(player, 'evade_next') and player.evade_next:
        messages.append(f"💨 {player.name} nimbly dodges the slow but devastating sentinel!")
        player.evade_next = False
        return messages
    
    if hasattr(player, 'shield_active') and player.shield_active:
        messages.append(f"🛡️ {player.name}'s shield cracks under the sentinel's thorned fists!")
        player.shield_active = False
        return messages
    
    player.health -= damage
    messages.append(f"🌹⚔️ Thorned fists crush {player.name} for {damage} devastating damage!")
    
    # Sentinel has chance to be destroyed after attacking
    if random.randint(1, 5) == 1:
        wizard.sentinel_active = False
        messages.append("🌿💨 The Thornforged Sentinel crumbles back into roots and bone!")
    
    return messages

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
