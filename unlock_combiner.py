# Credit to the explanation here: https://outfit-unlocker.sm.gbd.one/?popup=help
#
# I wrote this small utility to combine cosmetic unlocks, since some of the 
# new cosmetics in game can be hard to get, or are gated behind missable quests
# or high shop values.  Players can use this tool to "combine" unique unlocks
# so that everyone can sahre in the customization.
#
# Usage: 
# 1. Find unlock files (Generally in %appdata%/Axolot Games/Scrap Mechanic/User/User_YOUR_STEAM_ID/)
# 2. copy those files into the same directory as this script.
# 3. List the filenames in the "unlock_file_list" variable below
# 4. Find your Steam ID and put it after the "SteamID64 =" (instructions below)
# 5. Save the script and run it (requires Python 3)
# 6. Copy the created "unlock_output" file to where steam stores your original unlock file, and rename it to "unlock"
#
# WARNING: I recommend making a backup of your original unlock file in case things go wrong.  
# Worst case you could lose all cosmetic unlocks, so you'll want a fallback plan!
# 

from pathlib import Path
import zlib

################### INPUTS ###########################
# 64-bit steam ID can be found here: https://steamid.io/lookup 
SteamID64 = 
# List of unlock files in the working directory
unlock_file_list = ['unlock1', 'unlock2']
UUID_list_combined  = []


############## IMPLEMENTATION ########################
# Size in bytes of each cosmetic UUID
UUID_size = 16

# This loops over the unlock files, extracts the list of UUIDS, 
# and combines with previous lists (ignoring duplicates)
# Structure of the file is as follows:
#   1. 4 bytes of "magic number": 0x00 0x00 0x00 0x01
#   2. 4 bytes of crc32 checksum
#   3. 4 byte integer (32 bits) containing length of the UUID list
#   4. List of 16 bytes (128 bits) UUIDs
for unlock_file in unlock_file_list:
    p = Path(__file__).with_name(unlock_file)
    with p.open('rb') as f:
        magic_number = f.read(4)
        f.read(8) # Skip the checksum and length since we'll generate those
        UUID_list = []
        while True:
            chunk = f.read(UUID_size)
            if not chunk:
                break
            UUID_list.append(chunk)
    UUID_list_combined = list(set(UUID_list_combined + UUID_list))

# Construct the CRC32 checksum
constructed_crc_source = bytearray(SteamID64.to_bytes(8, byteorder= 'little'))
for x in UUID_list_combined:
    constructed_crc_source += bytearray(x)

constructed_checksum = zlib.crc32(constructed_crc_source)

# Construct the output binary with combined list and corrected CRC32 checksum
output = bytearray(magic_number)
output += constructed_checksum.to_bytes(4, byteorder= 'big')
output += len(UUID_list_combined).to_bytes(4, byteorder= 'big')
for x in UUID_list_combined:
    output += bytearray(x)

# Write the constructed binary to file
p = Path(__file__).with_name('unlock_output')
with p.open('wb') as f:
    f.write(output)
################### END ##############################