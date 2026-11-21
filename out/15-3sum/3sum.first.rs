use std::collections::HashSet;

impl Solution {
    pub fn three_sum(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result: HashSet<Vec<i32>> = HashSet::new();
        nums.sort();

        let mut c = nums.len() - 1;
        while c > 1 {
            let mut a = 0;
            let mut b = c - 1;

            while a != b {
                if nums[a] + nums[b] + nums[c] == 0 { result.insert(vec![nums[a], nums[b], nums[c]]); }
                if nums[a] + nums[b] + nums[c] > 0 { b-=1; }
                else { a+=1; }
            }
            c-=1;
        }
        Vec::from_iter(result)
    }
}