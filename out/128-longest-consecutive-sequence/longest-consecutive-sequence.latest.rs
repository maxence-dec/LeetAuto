use std::collections::HashSet;

impl Solution {
    pub fn longest_consecutive(nums: Vec<i32>) -> i32 {
        let mut set : HashSet<i32> = nums.into_iter().collect();
        let mut result: i32 = 0;
        for &start in &set {
            if set.contains(&(start-1)) { continue; }
            let mut cnt = 1;
            while set.contains(&(start+cnt)) { cnt+=1; }
            result = result.max(cnt);
        }
        result
    }
}