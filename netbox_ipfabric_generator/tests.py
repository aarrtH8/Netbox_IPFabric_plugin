"""
Unit tests for IP Fabric CSV Generator
"""
import unittest
from utils import parse_vlans, generate_vni, generate_csv_row


class TestVLANParsing(unittest.TestCase):
    """Test VLAN parsing functionality"""
    
    def test_single_vlan(self):
        """Test parsing a single VLAN"""
        result = parse_vlans("10")
        self.assertEqual(result, [10])
    
    def test_vlan_range(self):
        """Test parsing a VLAN range"""
        result = parse_vlans("10-15")
        self.assertEqual(result, [10, 11, 12, 13, 14, 15])
    
    def test_vlan_list(self):
        """Test parsing a list of VLANs"""
        result = parse_vlans("10,20,30")
        self.assertEqual(result, [10, 20, 30])
    
    def test_mixed_format(self):
        """Test parsing mixed ranges and values"""
        result = parse_vlans("10-12,20,25-27")
        self.assertEqual(result, [10, 11, 12, 20, 25, 26, 27])
    
    def test_with_spaces(self):
        """Test parsing with spaces (should be handled)"""
        result = parse_vlans("10-12, 20, 25")
        self.assertEqual(result, [10, 11, 12, 20, 25])
    
    def test_duplicates_removed(self):
        """Test that duplicates are removed"""
        result = parse_vlans("10,10,11,11")
        self.assertEqual(result, [10, 11])
    
    def test_sorted_output(self):
        """Test that output is sorted"""
        result = parse_vlans("30,10,20")
        self.assertEqual(result, [10, 20, 30])


class TestVNIGeneration(unittest.TestCase):
    """Test VNI (Network ID) generation"""
    
    def test_dc1_ext_thc_vlan11(self):
        """Test VNI for DC1_EXT + THC + VLAN 11"""
        result = generate_vni("DC1", "EXT", "THC", 11)
        self.assertEqual(result, "010211")
    
    def test_dc1_mut_int_vlan20(self):
        """Test VNI for DC1_MUT + INT + VLAN 20"""
        result = generate_vni("DC1", "MUT", "INT", 20)
        self.assertEqual(result, "020420")
    
    def test_dc1_mut_int_vlan11(self):
        """Test VNI for DC1_MUT + INT + VLAN 11"""
        result = generate_vni("DC1", "MUT", "INT", 11)
        self.assertEqual(result, "020411")
    
    def test_dc2_ext_agi_vlan50(self):
        """Test VNI for DC2_EXT + AGI + VLAN 50"""
        result = generate_vni("DC2", "EXT", "AGI", 50)
        self.assertEqual(result, "030850")
    
    def test_single_digit_vlan(self):
        """Test VNI with single digit VLAN (no padding)"""
        result = generate_vni("DC1", "EXT", "THC", 5)
        self.assertEqual(result, "01025")
    
    def test_high_vlan_number(self):
        """Test VNI with high VLAN number"""
        result = generate_vni("DC2", "MUT", "THC", 4094)
        self.assertEqual(result, "04024094")


class TestCSVRowGeneration(unittest.TestCase):
    """Test CSV row generation"""
    
    def test_basic_row_structure(self):
        """Test that basic row structure is correct"""
        row = generate_csv_row("DC1", "EXT", "THC", 11)
        
        # Check required fields
        self.assertEqual(row['fabric'], 'FABRIC_DC1_EXT')
        self.assertEqual(row['vrf'], 'NA')
        self.assertEqual(row['displayName'], 'V_DC1_EXT_THC_11')
        self.assertEqual(row['networkId'], '010211')
        self.assertEqual(row['vlanId'], '11')
        self.assertEqual(row['vlanName'], 'V_DC1_EXT_THC_11')
    
    def test_constant_values(self):
        """Test that constant values are set correctly"""
        row = generate_csv_row("DC1", "MUT", "INT", 20)
        
        self.assertEqual(row['networkTemplate'], 'Default_Network_Universal')
        self.assertEqual(row['networkExtensionTemplate'], 'Default_Network_Extension_Universal')
        self.assertEqual(row['type'], 'Normal')
        self.assertEqual(row['enableL3OnBorder'], 'false')
        self.assertEqual(row['enableIR'], 'false')
        self.assertEqual(row['rtBothAuto'], 'false')
        self.assertEqual(row['isLayer2Only'], 'true')
        self.assertEqual(row['ENABLE_NETFLOW'], 'false')
        self.assertEqual(row['tag'], '12345')
        self.assertEqual(row['nveId'], '1')
        self.assertEqual(row['mcastGroup'], '239.1.1.1')
    
    def test_naming_consistency(self):
        """Test that naming is consistent across fields"""
        row = generate_csv_row("DC2", "MUT", "AGI", 100)
        
        expected_name = 'V_DC2_MUT_AGI_100'
        self.assertEqual(row['displayName'], expected_name)
        self.assertEqual(row['networkName'], expected_name)
        self.assertEqual(row['vlanName'], expected_name)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions"""
    
    def test_min_vlan(self):
        """Test minimum VLAN (1)"""
        result = parse_vlans("1")
        self.assertEqual(result, [1])
        
        vni = generate_vni("DC1", "EXT", "THC", 1)
        self.assertEqual(vni, "01021")
    
    def test_max_vlan(self):
        """Test maximum VLAN (4094)"""
        result = parse_vlans("4094")
        self.assertEqual(result, [4094])
        
        vni = generate_vni("DC1", "EXT", "THC", 4094)
        self.assertEqual(vni, "01024094")
    
    def test_all_datacenters(self):
        """Test VNI for all datacenter combinations"""
        test_cases = [
            ("DC1", "RAH", "00"),
            ("DC1", "EXT", "01"),
            ("DC1", "MUT", "02"),
            ("DC2", "EXT", "03"),
            ("DC2", "MUT", "04"),
            ("DC2", "RAH", "05"),
        ]
        
        for dc, perimetre, expected_fabric_id in test_cases:
            vni = generate_vni(dc, perimetre, "THC", 10)
            self.assertTrue(vni.startswith(expected_fabric_id))


class TestDataValidation(unittest.TestCase):
    """Test data validation"""
    
    def test_vlan_range_parsing_invalid(self):
        """Test that invalid VLAN formats raise errors"""
        with self.assertRaises(ValueError):
            parse_vlans("abc")
        
        with self.assertRaises(ValueError):
            parse_vlans("10-")
        
        with self.assertRaises(ValueError):
            parse_vlans("-15")


def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestVLANParsing))
    suite.addTests(loader.loadTestsFromTestCase(TestVNIGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestCSVRowGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestDataValidation))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    import sys
    success = run_tests()
    sys.exit(0 if success else 1)
