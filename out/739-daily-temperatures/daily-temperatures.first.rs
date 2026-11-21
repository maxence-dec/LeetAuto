impl Solution {
    pub fn daily_temperatures(temperatures: Vec<i32>) -> Vec<i32> {
        let mut result: Vec<i32> = Vec::new();
        let mut stack: Vec<usize> = Vec::new();

        for idx in (0..temperatures.len()).rev() {
            let mut pop_cnt = 0;
            while stack.len() != 0 && temperatures[idx] >= temperatures[*stack.last().unwrap()] {
                stack.pop();
                pop_cnt+=1
            }
            result.push((stack.last().unwrap_or(&idx) - idx) as i32);
            stack.push(idx);
            print!("{:?}", stack);
        }
        result.reverse();
        result
    }
}