library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity counter_4bit is
    port (
        clk     : in  std_logic;
        reset   : in  std_logic;
        enable  : in  std_logic;
        count   : out std_logic_vector(3 downto 0)
    );
end entity counter_4bit;

architecture rtl of counter_4bit is
    signal count_reg : std_logic_vector(3 downto 0);
begin
    -- 4-bit Counter Implementation
    -- Features: reset, enable control
    -- Counts up on positive clock edge when enabled
    
    process(clk, reset)
    begin
        if reset = '1' then
            count_reg <= (others => '0');
        elsif rising_edge(clk) then
            if enable = '1' then
                count_reg <= count_reg + 1;
            end if;
        end if;
    end process;
    
    count <= count_reg;
end architecture rtl;

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity counter_4bit_tb is
end entity counter_4bit_tb;

architecture testbench of counter_4bit_tb is
    signal clk, reset, enable : std_logic;
    signal count : std_logic_vector(3 downto 0);
    
    component counter_4bit is
        port (
            clk     : in  std_logic;
            reset   : in  std_logic;
            enable  : in  std_logic;
            count   : out std_logic_vector(3 downto 0)
        );
    end component;
    
begin
    dut : counter_4bit
        port map (
            clk => clk,
            reset => reset,
            enable => enable,
            count => count
        );
    
    -- Clock generation
    process
    begin
        clk <= '0';
        wait for 5 ns;
        clk <= '1';
        wait for 5 ns;
    end process;
    
    process
    begin
        reset <= '1'; enable <= '0';
        wait for 20 ns;
        reset <= '0'; enable <= '1';
        wait for 100 ns;
        enable <= '0';
        wait for 50 ns;
        enable <= '1';
        wait for 100 ns;
        wait;
    end process;
end architecture testbench;