import { Checkbox, CheckboxGroup, SimpleGrid } from "@chakra-ui/react"

export const MyCheckboxGroup = ({ options, checkedValues, onChange, column }) => {
	return (
		<CheckboxGroup checked={checkedValues} onCheckedChange={onChange}>
			<SimpleGrid columns={column} gap={2}>
				{options.map((option) => (
					<Checkbox.Root key={option.code} value={option.id}>
						<Checkbox.HiddenInput />
						<Checkbox.Control />
						<Checkbox.Label>{option.label}</Checkbox.Label>
					</Checkbox.Root>
				))}
			</SimpleGrid>
		</CheckboxGroup>
	)
}
