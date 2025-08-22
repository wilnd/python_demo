import os


class CustomSharding:
    sorted_map = {}

    @staticmethod
    def get_fnv_hash(s):
        p = 16777619
        hash_val = 2166136261
        fnv_size = 4294967296
        for char in s:
            hash_val = ((hash_val ^ ord(char)) * p) % fnv_size
        return hash_val

    @classmethod
    def build_consistent_hash_ring(cls):
        table_name = "api_flow_"
        sharding_number = int(os.getenv("SHARDING-NUMBER", "80"))

        for i in range(sharding_number):
            each = table_name + str(i)
            cls.sorted_map[cls.get_fnv_hash(each)] = each
            for j in range(100):
                sub_key = each + "_VN_" + str(j)
                cls.sorted_map[cls.get_fnv_hash(sub_key)] = each

    @staticmethod
    def do_sharding(sharding_value):
        if not CustomSharding.sorted_map:
            CustomSharding.build_consistent_hash_ring()

        abs_hash = CustomSharding.get_fnv_hash(str(sharding_value))
        sorted_keys = sorted(CustomSharding.sorted_map.keys())

        for key in sorted_keys:
            if key >= abs_hash:
                return CustomSharding.sorted_map[key]

        return CustomSharding.sorted_map[sorted_keys[0]]


# 测试逻辑
if __name__ == "__main__":
    table = CustomSharding.do_sharding("W4684436")
    print("table:", table)
