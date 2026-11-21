impl Solution {
    pub fn three_sum(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result: Vec<Vec<i32>> = Vec::new();
        
        //nums.length >= 3 from description
        nums.sort();
        let mut c = nums.len() - 1;
        
        while c > 1{
            let mut a = 0;
            let mut b = c - 1;

            // 'nums[c] + nums[c-1] < 0' && nums sorted -> '2*nums[c-1] <= nums[c-1]+nums[c] < 0'
            //  -> 'nums[c-1] < 0'
            //  'a<b<=c-1' where (a,b,c) ints
            //  -> 'nums[a] + nums[b] <= 2*nums[c-1]'
            //  -> 'nums[a]+nums[b]+nums[c] <= 2*nums[c-1] + nums[c] < nums[c-1] + nums[c] < 0'
            //  Ccl: if nums[c] + nums[c-1] < 0, nums[a]+nums[b]+nums[c] = 0 has no solution
            if nums[c] + nums[b] < 0 { break; }
            if nums[c] + nums[0] + nums[1] <= 0 {
                while a < b {
                    if nums[a] + nums[b] + nums[c] == 0 { result.push(vec![nums[a], nums[b], nums[c]]); }
                    else if nums[a] + nums[b] + nums[c] > 0 { b-=1; continue; }
                    
                    a+=1;
                    while a != b && nums[a-1] == nums[a] { a+=1; }
                }
            }
            c-=1;
            while c > 0 && nums[c] == nums[c+1] { c-=1; }
        }
        result
    }
}