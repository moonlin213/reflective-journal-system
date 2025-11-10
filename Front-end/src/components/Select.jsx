import { createListCollection, Select, Portal } from "@chakra-ui/react"

export const MySelect = ({ options, value, onChange, onCancel, useKeyValuePairs = false, placeholder }) => {
	const items = useKeyValuePairs
		? options.map((o) => ({
				value: o.value,
				label: o.label,
		  }))
		: options.map((o) => ({
				value: o,
				label: o,
		  }))

	const collections = createListCollection({ items })

	return (
		<Select.Root
			value={[value]}
			collection={collections}
			onValueChange={(v) => onChange(v.value[0])}
			onInteractOutside={(e) => onCancel(e)}
		>
			<Select.HiddenSelect />
			<Select.Control>
				<Select.Trigger>
					<Select.ValueText placeholder={placeholder} />
				</Select.Trigger>
				<Select.IndicatorGroup>
					<Select.Indicator />
				</Select.IndicatorGroup>
			</Select.Control>
			<Portal>
				<Select.Positioner>
					<Select.Content zIndex={2000}>
						{collections.items.map((item) => (
							<Select.Item key={item.value} item={item}>
								<Select.ItemText>{item.label}</Select.ItemText>
								<Select.ItemIndicator />
							</Select.Item>
						))}
					</Select.Content>
				</Select.Positioner>
			</Portal>
		</Select.Root>
	)
}
