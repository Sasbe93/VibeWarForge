function InitMapData takes nothing returns nothing
    local integer x = 1
endfunction

function SpawnWave takes nothing returns nothing
    call InitMapData()
endfunction

function RunSetup takes nothing returns nothing
    // FakeCallInComment() should never trigger
    local string s = "FakeCallInString()"
    call InitMapData()
    call SpawnWave()
endfunction
